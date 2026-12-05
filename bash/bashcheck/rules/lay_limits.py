# python-kind: library
"""LAY: lines, functions and nesting (LAY-003 to LAY-007)."""
from __future__ import annotations

__all__ = ["Lay003", "Lay004", "Lay005", "Lay006", "Lay007"]

from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.lay_shared import _CASE, _FUNCTION, _IF, _end_line
from bashcheck.sources import SourceFile


_WHILE = "while"

_UNTIL = "until"

_FOR = "for"

_SELECT = "select"


class Lay003(TreeRule):
    """`then` and `do` share the line with their keyword.

    `then` and `do` share the line with `if`, `while`, `for` (`; then`):
    neither starts a line of its own.
    """

    rule_id = "BSH-LAY-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome(applicable=True)
        for node in tree.walk():
            positions = []
            if node.kind == _IF:
                positions = [branch.then_pos for branch in node.branches]
            elif node.kind in (_WHILE, _UNTIL, _FOR, _SELECT):
                positions = [node.do_pos]
            outcome.findings += [
                Finding(
                    line,
                    1,
                    "put `then` or `do` on the line of "
                    "its `if`, `while` or `for`, after a "
                    "`;`",
                )
                for line, col in positions
                if source.lines[line - 1][: col - 1].strip() == ""
            ]
        outcome.findings.sort(key=lambda finding: finding.line)
        return outcome


def _list_findings(
    opener_line: int | None, statements: list[Node]
) -> list[Finding]:
    """The statements of one list that share a line or end in `;`.

    The statements of one list: none shares a line with the opener or
    the command before it, none ends in `;`.

    Args:
        opener_line: The line of the list's opener, or None.
        statements: The statements.

    Returns:
        The findings.
    """
    found = []
    previous_end = opener_line or 0
    for statement in statements:
        if previous_end and statement.line <= previous_end:
            found.append(
                Finding(
                    statement.line,
                    statement.col,
                    "this command shares a line with another "
                    "command; put each on its own line",
                )
            )
        if statement.semicolon is not None and not statement.background:
            found.append(
                Finding(
                    statement.semicolon[0],
                    statement.semicolon[1],
                    "a `;` ends this command; put the next "
                    "command on its own line instead",
                )
            )
        previous_end = _end_line(statement)
    return found


def _lists(tree: Outline):
    """The statement lists of the script and of everything in it.

    (the line of the opener or None, the statements) of the script and
    of every block, branch and loop in it.

    Args:
        tree: The parsed script.

    Yields:
        The (opener line or None, statements) pairs.
    """
    yield None, tree.script.body
    for node in tree.walk():
        yield from _node_lists(node)


def _node_lists(node: Node):
    if node.kind in ("group", "subshell"):
        yield node.line, node.body
    elif node.kind == _IF:
        yield from _if_lists(node)
    elif node.kind in (_WHILE, _UNTIL, _FOR, _SELECT):
        yield node.do_pos[0], node.body
    elif node.kind == _CASE:
        for branch in node.branches:
            yield None, branch.body  # the pattern line is LAY-011's


def _if_lists(node: Node):
    for branch in node.branches:
        yield branch.then_pos[0], branch.body
    if node.else_body is not None:
        yield node.else_pos[0], node.else_body


class Lay004(TreeRule):
    """One command per line.

    `;` is used only before `then` and `do`.
    """

    rule_id = "BSH-LAY-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-004.

        Each command is on its own line: none shares a line with the
        opener of its block or with the command before it, and none ends
        in `;` except a background `&`. One finding per line.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        found: list[Finding] = []
        for opener_line, statements in _lists(tree):
            found += _list_findings(opener_line, statements)
        first: dict[int, Finding] = {}
        for finding in found:
            first.setdefault(
                finding.line, finding
            )  # a line that breaks the rule in two ways is reported once
        return Outcome(
            True,
            sorted(
                first.values(),
                key=lambda finding: (finding.line, finding.column),
            ),
        )


class Lay005(Rule):
    """Maximum line length: the threshold `max_line_length`."""

    rule_id = "BSH-LAY-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        tree, limit = source.outline, config.layout.max_line_length
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            # a line that starts inside a here-document or a multi-line
            # string is data and cannot be wrapped
            if len(line) <= limit or (
                tree is not None
                and tree.in_data(source.line_starts[number - 1])
            ):
                continue
            outcome.findings.append(
                Finding(
                    number,
                    len(line[:limit].encode("utf-8")) + 1,
                    f"the line is {len(line)} characters; the "
                    f"limit is {limit}",
                )
            )
        return outcome


class Lay006(TreeRule):
    """Maximum function length: `max_function_lines`.

    Maximum function length, from the `name() {` line to the closing
    brace: `max_function_lines`.
    """

    rule_id = "BSH-LAY-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _FUNCTION:
                outcome.applicable = True
                lines = node.end_line - node.line + 1
                if lines > config.layout.max_function_lines:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"function {node.name} is {lines} "
                            "lines; the limit is "
                            f"{config.layout.max_function_lines}",
                        )
                    )
        return outcome


def _adds_level(node: Node) -> bool:
    if node.kind in (_WHILE, _UNTIL, _FOR, _SELECT, _CASE, "subshell", _IF):
        return True
    return node.kind == "group" and not (
        node.parent is not None and node.parent.kind == _FUNCTION
    )


class Lay007(TreeRule):
    """Maximum block nesting depth: `max_nesting_depth`.

    Maximum block nesting depth: `max_nesting_depth`. A function's own
    braces do not count; each `if`, loop, `case`, subshell and group
    inside does (definition 7).
    """

    rule_id = "BSH-LAY-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-007.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome, limit = Outcome(), config.layout.max_nesting_depth

        def visit(node: Node, depth: int) -> None:
            if _adds_level(node):
                outcome.applicable = True
                depth += 1
                if depth == limit + 1:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"blocks are nested {depth} deep; the "
                            f"limit is {limit}",
                        )
                    )
            for child in node.children():
                visit(child, depth)
            for statements in node.substitutions():
                for child in statements:
                    visit(child, depth)

        visit(tree.script, 0)
        return outcome
