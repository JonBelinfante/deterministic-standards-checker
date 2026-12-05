# python-kind: library
"""CFG: checking numeric values (CFG-006)."""
from __future__ import annotations

__all__ = ["Cfg006", "INTEGER_SUFFIXES"]

import re
from typing import Iterator, NamedTuple

from bashcheck.blocks import functions
from bashcheck.commands import command_name
from bashcheck.config import Thresholds
from bashcheck.environment import imports
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import CaseBranch, Node
from bashcheck.outline.pieces import Part, Word
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.rules.cfg_shared import (
    _CHECKER,
    _DASH,
    _DECLARE,
    _LOCAL,
    _READONLY,
    _SIMPLE,
    _TEST,
    _TYPESET,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    expansions,
    iter_parts,
    param_name,
)


_SECOND_PARAMETER = re.compile(r"\$\{?2\b")

# `$name` or `${name`, with the whole name captured.
_VARIABLE_USE = re.compile(r"\$\{?([A-Za-z_]\w*)")

# A whole run of name characters.
_WORD_RUN = re.compile(r"\w+")

_NEWLINE = "\n"

_ARITH = "arith"

INTEGER_SUFFIXES = (
    "_days",
    "_count",
    "_seconds",
    "_port",
    "_size",
    "_limit",
    "_max",
    "_min",
    "_percent",
)


def _under(scope: Node, under: dict[int, list[Node]]) -> list[Node]:
    if id(scope) not in under:
        under[id(scope)] = list(scope.walk())
    return under[id(scope)]


def _option_values(fn: Node):
    """Find options that store `$2` under a numeric-looking name.

    The (name, statement) pairs where an option branch of an argument
    `case` assigns `$2` to a variable whose name ends like a number
    (`DAYS`, `COUNT`...).

    Args:
        fn: The function statement.

    Returns:
        The (name, statement) pairs.
    """
    out = []
    for node in fn.walk():
        if node.kind != "case":
            continue
        for branch in node.branches:
            if any(
                pattern.text.startswith(_DASH) for pattern in branch.patterns
            ):
                out += _numeric_assignments(branch)
    return out


def _numeric_assignments(branch: CaseBranch) -> list[tuple[str, Node]]:
    """The assignments in one case branch of `$2` to a numeric name.

    The (name, statement) pairs in one case branch that assign `$2` to a
    name that ends like a number.

    Args:
        branch: The case branch.

    Returns:
        The (name, statement) pairs.
    """

    out = []
    for stmt in branch.body:
        for sub in stmt.walk():
            out += [
                (assigned_name(word), sub)
                for word in assignment_words(sub)
                if _stores_a_number(word)
            ]
    return out


def _stores_a_number(word: Word) -> bool:
    """Whether an assignment stores `$2` under a numeric-looking name.

    Args:
        word: The assignment word.

    Returns:
        True when it does.
    """
    name = assigned_name(word).lower()
    return name.endswith(INTEGER_SUFFIXES) and bool(
        _SECOND_PARAMETER.search(word.text)
    )


def _requires_integer(node: Node, name: str) -> bool:
    return (
        node.kind == _SIMPLE
        and command_name(node) == "require_integer"
        and len(node.words_) > 2
        and any(
            param_name(part) == name for part in expansions(node.words_[2])
        )
    )


def _tested_as_integer(node: Node, name: str) -> bool:
    if node.kind != _TEST:
        return False
    text = " ".join(getattr(item, "text", "") for item in node.items)
    return (
        "=~" in text
        and any(found[1] == name for found in _VARIABLE_USE.finditer(text))
        and "INTEGER_PATTERN" in text
    )


def _uses(nodes: list[Node], name: str, skip: Node) -> list[tuple[int, int]]:
    """Where a value is passed to a command or used in arithmetic.

    Positions, in order, where the value is passed to a command or used
    in arithmetic, among the nodes under the place it is used.

    Args:
        nodes: The nodes under the place the value is used.
        name: The variable's name.
        skip: A statement to leave out.

    Returns:
        The positions, in order.
    """
    found = []
    for node in nodes:
        if node is skip or (
            node.kind == _SIMPLE
            and command_name(node)
            in (
                "require_integer",
                _LOCAL,
                _DECLARE,
                _TYPESET,
                _READONLY,
                "export",
            )
        ):
            continue
        if node.kind == _SIMPLE:
            found += _arithmetic_assignment_uses(node, name)
        for word in _words_to_search(node):
            found += _uses_in_word(node, word, name)
    return sorted(found)


def _words_to_search(node: Node):
    """The words of a command's arguments, or the text of an `(( ))`.

    The words of a command's arguments, or the text of an `(( ))`, as
    one word.

    Args:
        node: The statement.

    Returns:
        The words.
    """
    if node.kind == _SIMPLE:
        return node.words_[1:]
    if node.kind == _ARITH:
        return [
            Word(node.parts, 0, 0, node.text, line=node.line, col=node.col)
        ]
    return []


def _runs_of(text: str, name: str) -> Iterator[re.Match[str]]:
    """The places where a name stands whole in a text.

    Args:
        text: The text.
        name: The variable's name, made of name characters only.

    Yields:
        Each run of name characters that is the name, in order.
    """
    for found in _WORD_RUN.finditer(text):
        if found[0] == name:
            yield found


def _bare_use(text: str, name: str) -> re.Match[str] | None:
    """The first place where a name stands with no expansion sign.

    Args:
        text: The arithmetic text.
        name: The variable's name, made of name characters only.

    Returns:
        The first whole run that is the name and does not follow `$` or
        `{`, or None.
    """
    for found in _runs_of(text, name):
        if text[: found.start()][-1:] not in ("$", "{"):
            return found
    return None


def _arithmetic_assignment_uses(node: Node, name: str):
    """Uses made by arithmetic in an assignment, not by a plain copy.

    `x=$(( n + 1 ))` is arithmetic and a use; `x="${n}"` is a copy and
    is not.

    Args:
        node: The statement.
        name: The variable's name.

    Returns:
        The positions of the uses.
    """
    found = []
    for word in node.assigns:
        for part in word.parts:
            match = part.kind == _ARITH and next(
                _runs_of(part.text, name), None
            )
            if match:
                found.append(
                    (
                        part.line or node.line,
                        (part.col or node.col)
                        + len(part.text[: match.start()].encode("utf-8")),
                    )
                )
    return found


def _uses_in_word(node: Node, word: Word, name: str):
    """Positions of a variable within one word.

    Positions of `$name`, `${name}` and a bare `name` inside arithmetic,
    within one word.

    Args:
        node: The statement.
        word: The word.
        name: The variable's name.

    Returns:
        The positions.
    """
    found = []
    for part in iter_parts(word.parts):
        found += _uses_in_part(node, part, name)
    return found


def _uses_in_part(node: Node, part: Part, name: str) -> list[tuple[int, int]]:
    """The position of a variable in one part of a word.

    The position of `name` in one part of a word: the part is `${name}`,
    or `name` sits bare in arithmetic.

    Args:
        node: The statement.
        part: The part of a word.
        name: The variable's name.

    Returns:
        The position in a list, or an empty list.
    """
    if part.kind == "param" and param_name(part) == name:
        return [(part.line or node.line, part.col or node.col)]
    bare = _in_arithmetic(node, part) and _bare_use(part.text, name)
    return (
        [_bare_position(node, part, part.text[: bare.start()])] if bare else []
    )


def _in_arithmetic(node: Node, part) -> bool:
    """Whether the part is arithmetic text.

    The part is arithmetic text: an `$(( ))`, or a literal inside an `((
    ))` command.

    Args:
        node: The statement holding the part.
        part: The part of a word.

    Returns:
        True when the part is arithmetic text.
    """
    return (node.kind == _ARITH and part.kind == "lit") or part.kind == _ARITH


def _bare_position(node: Node, part: Part, before: str) -> tuple[int, int]:
    """The position of the text after a marker inside a part.

    The line and column of the text that follows `before` inside a part.

    Args:
        node: The statement holding the part.
        part: The part of a word.
        before: The text just before the position.

    Returns:
        The (line, column).
    """
    line = (part.line or node.line) + before.count("\n")
    col = len(before.rsplit(_NEWLINE, 1)[-1].encode("utf-8")) + (
        (part.col or node.col) if _NEWLINE not in before else 1
    )
    return line, col


class _Obligation(NamedTuple):
    """A value that must be checked as a number.

    Attributes:
        name: The variable's name.
        home: The function that must check it, or None if it is missing.
        uses_in: The node under which it is used.
        where: The statement that supplies the value.
    """

    name: str
    home: Node | None
    uses_in: Node
    where: Node


def _obligations(source: SourceFile, tree: Outline) -> list[_Obligation]:
    """Each numeric value of the file: the imports, then the options.

    Args:
        source: The file being judged.
        tree: The parsed script.

    Returns:
        The values that must be checked.
    """
    fns = functions(source)
    owed = [
        _Obligation(name, fns.get(_CHECKER), tree.script, node)
        for node, name, _ in imports(source)
        if name.lower().endswith(INTEGER_SUFFIXES)
    ]
    for fn in fns.values():
        owed += [
            _Obligation(name, fn, fn, assignment)
            for name, assignment in _option_values(fn)
        ]
    return owed


def _unchecked_use(
    owed: _Obligation, uses: list[tuple[int, int]], check: int | None
) -> Finding | None:
    """What is wrong with the uses of a value, given its check.

    Args:
        owed: The value.
        uses: The positions of its uses, in order.
        check: The line of the first check, or None.

    Returns:
        The finding, or None.
    """
    if check is None:
        return Finding(
            uses[0][0],
            uses[0][1],
            f"`{owed.name}` is used but never checked to be a whole number",
        )
    early = [
        use
        for use in uses
        if owed.home.line <= use[0] <= owed.home.end_line and use[0] < check
    ]
    if not early:
        return None
    return Finding(
        early[0][0],
        early[0][1],
        f"`{owed.name}` is used before it is checked to be a whole number",
    )


def _first_check(nodes: list[Node], name: str) -> int | None:
    """The first line where a name is checked as an integer.

    The first line where `name` is checked as an integer, by
    `require_integer` or by `[[ ... =~ ${INTEGER_PATTERN} ]]`, or
    None if it never is. `nodes` are the nodes under the place it
    must be checked.

    Args:
        nodes: The nodes under the place it must be checked.
        name: The variable's name.

    Returns:
        The line, or None if it never is.
    """
    lines = [
        node.line
        for node in nodes
        if _requires_integer(node, name) or _tested_as_integer(node, name)
    ]
    return min(lines) if lines else None


class Cfg006(TreeRule):
    """A numeric value is checked as an integer before first use.

    A numeric value is checked against an integer pattern before first
    use (definition 14; a risky rule).
    """

    rule_id = "BSH-CFG-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        # the nodes under a scope, listed once for all the names checked
        # against it
        under: dict[int, list[Node]] = {}
        for owed in _obligations(source, tree):
            outcome.applicable = True
            uses = _uses(_under(owed.uses_in, under), owed.name, owed.where)
            if not uses:
                continue
            check = None
            if owed.home is not None:
                check = _first_check(_under(owed.home, under), owed.name)
            finding = _unchecked_use(owed, uses, check)
            if finding is not None:
                outcome.findings.append(finding)
        return outcome
