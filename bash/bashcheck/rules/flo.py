# python-kind: library
"""FLO: control flow (FLO-001 to FLO-005)."""
from __future__ import annotations

__all__ = [
    "ARITH_COMPARISON",
    "Flo001",
    "Flo002",
    "Flo003",
    "Flo004",
    "Flo005",
    "VARIABLE",
]

import re

from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.rules.flo_shared import GLOB, _FOR, _SIMPLE, _UNTIL, _WHILE
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of


_COMPARISON_ITEMS = 3

VARIABLE = re.compile(r'^"?\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?"?$')

ARITH_COMPARISON = re.compile(
    r"""
    ^\s*([A-Za-z_][A-Za-z0-9_]*)    # the variable
    \s*==\s*[0-9]+\s*$              # compared with a number
    """,
    re.VERBOSE,
)


def _ifs(tree) -> list[Node]:
    return [node for node in tree.walk() if node.kind == "if"]


def _is_colon(node: Node) -> bool:
    return (
        node.kind == _SIMPLE
        and not node.assigns
        and not node.redirs
        and words_of(node) == [":"]
    )


class Flo001(TreeRule):
    """An `if` has at most `max_elif_branches` `elif` branches."""

    rule_id = "BSH-FLO-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            outcome.applicable = True
            elifs = [branch for branch in node.branches if branch.kw == "elif"]
            if len(elifs) > config.constructs.max_elif_branches:
                extra = elifs[config.constructs.max_elif_branches]
                outcome.findings.append(
                    Finding(
                        extra.line,
                        extra.col,
                        f"{len(elifs)} `elif` branches; the limit "
                        f"is {config.constructs.max_elif_branches}",
                    )
                )
        return outcome


def _test_variable(node: Node) -> str | None:
    """The variable of a test that compares it with a plain literal.

    `[[ $x == literal ]]` or `[ $x = literal ]`: the variable, when the
    literal has no glob character.

    Args:
        node: The statement.

    Returns:
        The variable, or None.
    """
    items = [getattr(item, "text", None) for item in node.items]
    words = node.items
    if _compares_to_a_literal(items, words):
        match = VARIABLE.match(items[0] or "")
        literal_value = words[2].static_value()
        if (
            match
            and literal_value is not None
            and not GLOB.search(literal_value)
        ):
            return match.group(1)
    return None


def _compares_to_a_literal(items: list[str | None], words: list[Word]) -> bool:
    return (
        len(items) == _COMPARISON_ITEMS
        and items[1] in ("==", "=")
        and hasattr(words[2], "static_value")
    )


class Flo002(TreeRule):
    """An `if` chain on one variable against literals is a `case`.

    An `if`/`elif` chain on one variable against literals is a `case`
    (definition 3).
    """

    rule_id = "BSH-FLO-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) < 2:
                continue
            outcome.applicable = True
            names = {self._variable(branch.cond) for branch in node.branches}
            if len(names) == 1 and None not in names:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"every branch compares `{names.pop()}` "
                        "with a literal; use `case`",
                    )
                )
        return outcome

    def _variable(self, cond: list[Node]) -> str | None:
        """The one variable a condition compares with literals.

        The one variable a condition compares with literals, or None.

        Args:
            cond: The condition.

        Returns:
            The variable, or None.
        """
        if len(cond) != 1:
            return None
        node = cond[0]
        if node.kind == "andor":
            return self._alternatives(node)
        if node.kind == "arith":
            match = ARITH_COMPARISON.match(node.text)
            return match.group(1) if match else None
        return _test_variable(node) if node.kind == "test" else None

    def _alternatives(self, node: Node) -> str | None:
        """The one variable that every alternative of an `||` compares.

        `a == 1 || a == 2`: the one variable every alternative compares.

        Args:
            node: The statement.

        Returns:
            The variable, or None.
        """
        if any(op != "||" for op in node.ops):
            return None
        names = {self._variable([item]) for item in node.items}
        return names.pop() if len(names) == 1 else None


class Flo003(TreeRule):
    """An `if` with any `elif` ends with an explicit `else`."""

    rule_id = "BSH-FLO-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) > 1:
                outcome.applicable = True
                if node.else_body is None:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "an `if` with `elif` has no `else`",
                        )
                    )
        return outcome


def _has_a_default(case: Node) -> bool:
    """Whether a `case` has a branch with the pattern `*`.

    Args:
        case: The `case` statement.

    Returns:
        True when it has.
    """
    return any(
        any(pattern.text == "*" for pattern in branch.patterns)
        for branch in case.branches
    )


class Flo004(TreeRule):
    """Every `case` has a `*)` branch."""

    rule_id = "BSH-FLO-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = True
                if not _has_a_default(node):
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "this `case` has no `*)` branch",
                        )
                    )
        return outcome


def _bodies(node: Node) -> list[list[Node]]:
    """The statement lists of an `if`, a loop or a group.

    The statement lists of an `if`, a loop or a group; a `case` is
    judged branch by branch.

    Args:
        node: The statement.

    Returns:
        The statement lists.
    """
    if node.kind == "if":
        return [branch.body for branch in node.branches] + (
            [node.else_body] if node.else_body is not None else []
        )
    if node.kind in (_WHILE, _UNTIL, _FOR, "select", "group"):
        return [node.body]
    return []


def _case_findings(node: Node) -> list[Finding]:
    found = []
    for branch in node.branches:
        if not branch.body:
            found.append(
                Finding(
                    branch.line, branch.col, "this `case` branch does nothing"
                )
            )
        elif len(branch.body) == 1 and _is_colon(branch.body[0]):
            found.append(
                Finding(
                    branch.body[0].line,
                    branch.body[0].col,
                    "this `case` branch is only `:`",
                )
            )
    return found


class Flo005(TreeRule):
    """No empty branch, and no branch containing only `:`.

    No empty branch, and no branch containing only `:` (definition 4).
    """

    rule_id = "BSH-FLO-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-005.

        Report a branch, loop body or group that is only `:`, and a
        `case` branch that is empty or only `:`. Applicable to a file
        that has any of these constructs.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = outcome.applicable or bool(node.branches)
                outcome.findings += _case_findings(node)
            for body in _bodies(node):
                outcome.applicable = True
                if len(body) == 1 and _is_colon(body[0]):
                    outcome.findings.append(
                        Finding(
                            body[0].line,
                            body[0].col,
                            "this branch is only `:`; invert the condition",
                        )
                    )
        return outcome
