# python-kind: library
"""LAY: how the file is laid out (LAY-001 and LAY-002)."""
from __future__ import annotations

__all__ = ["Lay001", "Lay002", "STATE_NAMES"]

import re

from bashcheck.blocks import is_version_guard
from bashcheck.commands import is_declaration, is_let, literal
from bashcheck.config import Thresholds
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, plural
from bashcheck.rules.lay_shared import _FUNCTION, _IF, _end_line
from bashcheck.sources import SourceFile


_DECLARED = re.compile(r"^([A-Za-z_]\w*)(\+?=|$)")

# The assignment sign and the opening of the expansion, after the name.
_IMPORT_OPENING = re.compile(r'\+?="?\$\{')

_RUNTIME = "runtime"

_GROUP_BY_COMMAND = {
    "set": "strict",
    "shopt": _RUNTIME,
    "export": _RUNTIME,
    "trap": "traps",
}

_ENVIRONMENT = "environment"


class Lay001(Rule):
    """Indent with spaces.

    Indent with spaces. No tabs outside quoted strings and here-document
    bodies.
    """

    rule_id = "BSH-LAY-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        tree = source.outline
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            tab = line.find("\t")
            if tab < 0 or (
                tree is not None
                and tree.in_data(source.line_starts[number - 1] + tab)
            ):
                continue
            outcome.findings.append(
                Finding(
                    number,
                    len(line[:tab].encode("utf-8")) + 1,
                    "the line contains a tab",
                )
            )
        return outcome


STATE_NAMES = {"RUN_LOG", "CLEANUP_PATHS"}


def _group(node: Node) -> str:
    """The top-level group a statement belongs to.

    The top-level group a statement belongs to. A statement that is not
    a named command (an `if`, a `&&` list, `let`, a declaration with no
    name) sits with the environment block, like the line that reads a
    configuration file.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """
    node = _negated_command(node)
    if node.kind == _FUNCTION:
        return "function " + node.name
    if node.kind == _IF:
        return "guard" if is_version_guard(node) else _ENVIRONMENT
    if node.kind != "simple" or not node.words_:
        return _ENVIRONMENT
    return _simple_group(node)


def _negated_command(node: Node) -> Node:
    """`! cmd` is the command it negates.

    Args:
        node: The statement.

    Returns:
        The command, or the node itself.
    """
    if node.kind == "pipeline" and node.negated and len(node.stages) == 1:
        return node.stages[0]
    return node


def _simple_group(node: Node) -> str:
    if is_declaration(node):
        return _declaration_group(node)
    if is_let(node):
        return _ENVIRONMENT
    return _command_group(node)


def _declaration_group(node: Node) -> str:
    """The group of a declaration statement.

    The group of `readonly`, `export`, `declare` and `local` statements.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """
    variant, name = node.words_[0].text, _declared_name(node)
    if variant == "readonly":
        return _readonly_group(node, name)
    if variant == "export":
        return _RUNTIME
    if name in STATE_NAMES:
        return "constants"
    return "other" if name else _ENVIRONMENT


def _is_imported(rest: str, name: str) -> bool:
    """Whether a name is given its own value, or else a default.

    Args:
        rest: The word after the name.
        name: The variable's name.

    Returns:
        True if it does.
    """
    opening = _IMPORT_OPENING.match(rest)
    if opening is None:
        return False
    return rest.startswith((f"{name}:-", f"{name}:?"), opening.end())


def _readonly_group(node: Node, name: str) -> str:
    """The group of one `readonly` statement.

    A `readonly NAME="${NAME:-default}"` is an imported value (the
    environment block); any other is a constant.

    Args:
        node: The statement.
        name: The variable's name.

    Returns:
        The environment block or the constants.
    """
    if not name:
        return _ENVIRONMENT
    text = [
        word.text for word in node.words_[1:] if word.text.startswith(name)
    ][
        0
    ]  # `name` came from one of them
    return (
        _ENVIRONMENT if _is_imported(text[len(name) :], name) else "constants"
    )


def _command_group(node: Node) -> str:
    """The group of an ordinary command, by the command it runs.

    The group of an ordinary command, by the command it runs.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """

    word = literal(node.words_[0])
    if word is None:
        return _ENVIRONMENT
    group = _GROUP_BY_COMMAND.get(word, "other")
    if (
        word == "main"
        and len(node.words_) == 2
        and node.words_[1].text == '"$@"'
    ):
        group = "entry"
    return group


def _declared_name(node: Node) -> str:
    """The variable a declaration names.

    The variable a declaration names: the first argument that is a name
    or an assignment.

    Args:
        node: The statement.

    Returns:
        The first argument that is a name or assignment, or empty.
    """
    for word in node.words_[1:]:
        match = _DECLARED.match(word.text)
        if match:
            return match.group(1)
    return ""


def _group_start(source: SourceFile, line: int) -> int:
    """The first line of a statement or of the comment block above it.

    The first line of the comment block directly above the statement, or
    the statement's own line.

    Args:
        source: The file being judged.
        line: The line of the statement.

    Returns:
        The line number.
    """
    tree, start = source.outline, line
    while start > 1:
        above = source.lines[start - 2]
        is_comment = above.strip().startswith("#") and not (
            tree is not None and tree.in_data(source.line_starts[start - 2])
        )
        if not is_comment:
            break
        start -= 1
    return start


class Lay002(Rule):
    """Top-level groups are separated by exactly one blank line.

    Top-level groups are separated by exactly one blank line, and there
    is none inside a group. The groups are: the strict-mode line; the
    version guard; the `shopt` and locale lines; the environment block
    (`readonly NAME="${NAME:-...}"`); the other constants and state;
    each function; the traps; the entry point. A comment block belongs
    to the statement under it.
    """

    rule_id = "BSH-LAY-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or len(tree.script.body) < 2:
            return Outcome()
        statements = tree.script.body
        outcome = Outcome(applicable=True)
        for index in range(1, len(statements)):
            previous, current = statements[index - 1], statements[index]
            want = 0 if _group(previous) == _group(current) else 1
            got = self._blank_lines(source, previous, current)
            if got != want:
                outcome.findings.append(
                    Finding(
                        current.line,
                        1,
                        f"expected {plural(want, 'blank line')} "
                        "before this group, found "
                        f"{plural(got, 'blank line')}",
                    )
                )
        return outcome

    def _blank_lines(
        self, source: SourceFile, previous: Node, current: Node
    ) -> int:
        """The blank lines between a statement and the next group.

        The blank lines between the end of one statement and the start
        of the group of the next.

        Args:
            source: The file being judged.
            previous: The earlier statement.
            current: The later statement.

        Returns:
            The count.
        """
        start = _group_start(source, current.line)
        return sum(
            1
            for index in range(_end_line(previous) + 1, start)
            if index <= len(source.real_lines)
            and not source.lines[index - 1].strip()
        )
