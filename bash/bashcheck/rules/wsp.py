# python-kind: library
"""WSP: whitespace (WSP-001, WSP-002 and WSP-004)."""
from __future__ import annotations

__all__ = ["Wsp001", "Wsp002", "Wsp004"]

from typing import Callable

from bashcheck.config import Thresholds
from bashcheck.outline import Node, Outline
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.wsp_shared import (
    _BLANKS,
    _ENCODING,
    _GROUP,
    _SPACE,
    _SUBSHELL,
)
from bashcheck.sources import SourceFile


class Wsp001(Rule):
    """No trailing whitespace; blank lines are empty.

    Whitespace inside a quoted string or a here-document body is data
    and is never flagged. This rule works on raw text, so it still runs
    when the file does not parse; there is then no outline to say what
    is data, so every line is checked.
    """

    rule_id = "BSH-WSP-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-WSP-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        outcome = Outcome(applicable=True)
        tree = source.outline
        for number, line in source.real_lines:
            trimmed = line.rstrip(_BLANKS)
            if len(trimmed) == len(line):
                continue
            newline_offset = source.line_starts[number - 1] + len(line)
            if tree is not None and tree.in_data(newline_offset):
                continue  # a line inside a multi-line string ends in data
            kept = len(trimmed.encode(_ENCODING))
            if kept == 0:
                detail = (
                    "the line has only whitespace; blank lines must be empty"
                )
            else:
                extra = len(line) - len(trimmed)
                detail = f"the line ends with {extra} whitespace character" + (
                    "" if extra == 1 else "s"
                )
            outcome.findings.append(Finding(number, kept + 1, detail))
        return outcome


def _detail(
    number: int,
    total: int,
    blank: Callable[[int], bool],
    openers: set[int],
    closers: set[int],
) -> str | None:
    """What is wrong with one blank line.

    Args:
        number: The line number of the blank line.
        total: The number of lines.
        blank: Says whether a line is blank.
        openers: The lines that open a block.
        closers: The lines that close a block.

    Returns:
        The reason, or None for an ordinary blank line between two lines
        of code.
    """
    detail = None
    if number == 1:
        detail = "the file starts with a blank line"
    elif number == total:
        detail = "the file ends with a blank line"
    elif blank(number - 1):
        detail = "two blank lines in a row"
    elif number - 1 in openers:
        detail = "a blank line directly after an opener"
    elif number < total and number + 1 in closers:
        detail = "a blank line directly before a closer"
    return detail


def _bounds(node: Node, openers: set[int], closers: set[int]) -> None:
    """Add the lines of the openers and closers of a compound command.

    Args:
        node: The syntax node.
        openers: The set of opener lines to add to.
        closers: The set of closer lines to add to.
    """
    kind = node.kind
    if kind in (_GROUP, _SUBSHELL):
        openers.add(node.line)
    elif kind == "if":
        openers.update(branch.then_pos[0] for branch in node.branches)
        if node.else_pos is not None:
            openers.add(node.else_pos[0])
    elif kind in ("while", "until", "for", "select"):
        openers.add(node.do_pos[0])
    if (
        kind
        in (_GROUP, _SUBSHELL, "if", "while", "until", "for", "select", "case")
        and node.close is not None
    ):
        closers.add(node.close[0])


class Wsp002(Rule):
    """No blank line just inside a block, and none consecutive.

    No blank line directly after an opener (`{`, `then`, `do`, `else`,
    `(`) or directly before a closer (`}`, `fi`, `done`, `esac`, `)`).
    No blank lines at the start or end of the file.
    """

    rule_id = "BSH-WSP-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the blank lines of the file.

        None at the start or end of the file, no two in a row, none
        right after an opener or right before a closer. Blank lines
        inside here-document bodies are data.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        lines = source.real_lines
        if not lines:
            return Outcome()
        tree = source.outline
        openers, closers = set(), set()
        for node in tree.walk() if tree is not None else []:
            _bounds(node, openers, closers)

        def blank(number: int) -> bool:
            text = lines[number - 1][1]
            return not text.strip() and not (
                tree is not None
                and tree.in_data(source.line_starts[number - 1])
            )

        outcome = Outcome(applicable=True)
        for number in range(1, len(lines) + 1):
            detail = (
                _detail(number, len(lines), blank, openers, closers)
                if blank(number)
                else None
            )
            if detail is not None:
                outcome.findings.append(Finding(number, 1, detail))
        return outcome


def _gap_before(comment, source: SourceFile, index: int) -> list[Finding]:
    """An inline comment has exactly one space before the `#`.

    Args:
        comment: The comment.
        source: The file being judged.
        index: The character place of the `#` in its line.

    Returns:
        The findings.
    """
    before = source.lines[comment.line - 1][:index]
    gap = before[len(before.rstrip(_BLANKS)) :]
    if gap == _SPACE:
        return []
    column = (
        comment.col
        if not gap
        else _fault_column(source, comment.line, index - len(gap), gap, _SPACE)
    )
    return [
        Finding(
            comment.line,
            column,
            "an inline comment has exactly one space before `#`",
        )
    ]


def _comment_faults(comment, source: SourceFile) -> list[Finding]:
    """The spaces before and after an inline comment's `#`.

    Args:
        comment: The comment.
        source: The file being judged.

    Returns:
        The findings.
    """
    line_text = source.lines[comment.line - 1]
    index = len(
        line_text.encode(_ENCODING)[: comment.col - 1].decode(
            _ENCODING, errors="ignore"
        )
    )
    faults = [] if comment.own_line else _gap_before(comment, source, index)
    after = comment.text[1:]
    if after and not (
        len(after) >= 2 and after[0] == _SPACE and after[1] not in _BLANKS
    ):
        faults.append(
            Finding(
                comment.line,
                comment.col + 1,
                "a comment's `#` must be followed by exactly one space",
            )
        )
    return faults


def _add(found: dict[int, Finding], finding: Finding) -> None:
    if (
        finding.line not in found
        or finding.column < found[finding.line].column
    ):
        found[finding.line] = finding


class Wsp004(TreeRule):
    """An inline comment has one space before `#` and one after it.

    Every `#` is followed by exactly one space (except `#!` on the first
    line).
    """

    rule_id = "BSH-WSP-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the spaces around the `#` of each comment.

        A comment's `#` is followed by exactly one space, and an inline
        comment has exactly one space before its `#`. The shebang is not
        a comment. One finding per line.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        found: dict[int, Finding] = {}
        for comment in tree.comments:
            if (
                comment.line == 1
                and comment.col == 1
                and comment.text.startswith("#!")
            ):
                continue  # the shebang
            outcome.applicable = True
            for finding in _comment_faults(comment, source):
                _add(found, finding)
        outcome.findings = sorted(
            found.values(), key=lambda entry: (entry.line, entry.column)
        )
        return outcome


# -- WSP-003, WSP-005 and WSP-006 look at the gaps between tokens
# ---------------------------------------


def _fault_column(
    source: SourceFile, line: int, start: int, actual: str, wanted: str
) -> int:
    """Find the byte column of the first difference in a gap.

    The difference is between the whitespace found and the whitespace
    wanted.

    Args:
        source: The file being judged.
        line: The line number.
        start: The character index in the line where the gap begins.
        actual: The whitespace found.
        wanted: The whitespace wanted.

    Returns:
        The column. If the gap is too short, it is the column of the
        character after it.
    """
    differs = next(
        (
            index
            for index, (found, expected) in enumerate(zip(actual, wanted))
            if found != expected
        ),
        min(len(actual), len(wanted)),
    )
    return len(source.lines[line - 1][: start + differs].encode(_ENCODING)) + 1
