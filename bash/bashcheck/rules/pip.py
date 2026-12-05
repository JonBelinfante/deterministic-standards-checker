# python-kind: library
"""PIP: pipelines and chains (PIP-001, 002, 004, 005, 006).

PIP-003 does not exist in the standard.
"""
from __future__ import annotations

__all__ = ["LOOPS", "Pip001", "Pip002", "Pip004", "Pip005", "Pip006"]

from bashcheck.commands import calls, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile

_LATER_STAGE_OFFSET = 3

_PIPELINE = "pipeline"

LOOPS = ("while", "until", "for", "select")


def _rest_is_empty(source: SourceFile, line: int, column: int) -> bool:
    """Whether nothing but a comment follows the pipe at this position.

    Args:
        source: The file being judged.
        line: The line number.
        column: The column.

    Returns:
        True if nothing else follows.
    """
    text = (
        source.lines[line - 1]
        .encode("utf-8")[column:]
        .decode("utf-8", errors="ignore")
        .strip()
    )
    return text == "" or text.startswith("#")


def _indent(source: SourceFile, line: int) -> int:
    text = source.lines[line - 1]
    return len(text) - len(text.lstrip(" "))


def _layout_fault(
    source: SourceFile, node: Node
) -> tuple[int, int, str] | None:
    """The first stage of a long pipeline that is laid out wrongly.

    Args:
        source: The file being judged.
        node: The pipeline.

    Returns:
        The line, column and detail, or None.
    """
    base = _indent(source, node.stages[0].line)
    for index, (line, col) in enumerate(node.op_pos):
        if not _rest_is_empty(source, line, col):
            return (line, col, "the `|` is not at the end of its line")
        # a pipe that ends its line leaves the next stage on a later
        # line
        follower = node.stages[index + 1]
        if follower.col != base + _LATER_STAGE_OFFSET:
            return (
                follower.line,
                follower.col,
                "a later stage is indented two spaces from the first",
            )
    return None


class Pip001(TreeRule):
    """A pipeline of more than two stages has one stage on each line.

    `|` ends each line and the next stage is indented.
    """

    rule_id = "BSH-PIP-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PIP-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _PIPELINE or len(node.stages) <= 2:
                continue
            outcome.applicable = True
            fault = _layout_fault(source, node)
            if fault:
                outcome.findings.append(Finding(*fault))
        return outcome


class Pip002(TreeRule):
    """`A && B || C` is not allowed."""

    rule_id = "BSH-PIP-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PIP-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "andor":
                continue
            outcome.applicable = True
            for index, op in enumerate(node.ops):
                if op == "||" and "&&" in node.ops[:index]:
                    outcome.findings.append(
                        Finding(
                            *node.op_pos[index],
                            "`A && B || C` runs C when B fails; use an `if`",
                        )
                    )
                    break
        return outcome


class Pip004(TreeRule):
    """No `xargs`."""

    rule_id = "BSH-PIP-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PIP-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            outcome.applicable = True
            if effective_command(node)[0] == "xargs":
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        "`xargs` splits on spaces; use `find "
                        "-exec ... +` or a `while read` loop",
                    )
                )
        return outcome


def _is_cat_of_one_file(first) -> bool:
    """Whether a stage is `cat file` and nothing more.

    Args:
        first: The first stage.

    Returns:
        True for one argument that is not an option, with no
        redirection.
    """
    if first.kind != "simple" or first.redirs:
        return False
    name, args = effective_command(first)
    return (
        name == "cat"
        and len(args) == 1
        and not (literal(args[0]) or "").startswith("-")
    )


class Pip005(TreeRule):
    """No `cat file | cmd`."""

    rule_id = "BSH-PIP-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PIP-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _PIPELINE:
                continue
            outcome.applicable = True
            first = node.stages[0]
            if _is_cat_of_one_file(first):
                outcome.findings.append(
                    Finding(
                        first.line,
                        first.col,
                        "`cat file | cmd` is `cmd < file`",
                    )
                )
        return outcome


def _loop_stages(node: Node) -> list[Finding]:
    """Each loop that is a stage of a pipeline.

    Args:
        node: The pipeline.

    Returns:
        The findings.
    """
    return [
        Finding(
            stage.line,
            stage.col,
            "a loop in a pipeline runs in a "
            "subshell; feed it with `<` or "
            "`<<<`",
        )
        for stage in node.stages
        if stage.kind in LOOPS
    ]


class Pip006(TreeRule):
    """No loop as a pipeline stage, and no process substitution."""

    rule_id = "BSH-PIP-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PIP-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _PIPELINE:
                outcome.applicable = True
                outcome.findings += _loop_stages(node)
        substitutions = [
            Finding(part.line, part.col, "process substitution is not allowed")
            for part, _ in tree.parts()
            if part.kind == "procsub"
        ]
        if substitutions:
            outcome.applicable = True
            outcome.findings += substitutions
        return outcome
