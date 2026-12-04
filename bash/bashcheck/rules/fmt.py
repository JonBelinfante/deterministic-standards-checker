# python-kind: library
"""FMT: how the code is laid out (FMT-001 to FMT-005).

FMT-001, 002, 004 and 005 depend on where each line should be, which
comes from the shared IndentPlan (bashcheck/layout.py). FMT-003 and 006
to 008 look at the script directly.

"""
from __future__ import annotations

__all__ = ["COMMENT_BEFORE", "Fmt001", "Fmt002", "Fmt003", "Fmt004", "Fmt005"]

import re

from bashcheck.config import Thresholds
from bashcheck.outline import Node
from bashcheck.rules.base import Finding
from bashcheck.rules.fmt_shared import _SPACE, _NeedsTree
from bashcheck.sources import SourceFile


class Fmt001(_NeedsTree):
    """Bodies are two spaces deeper than their opener's line.

    The top level starts at column 1. Every body is two spaces deeper
    than the line holding its opener: if, elif, else, loops, case
    patterns and branches, functions, { } groups, ( ) subshells, and the
    elements of a multi-line array.
    """

    rule_id = "BSH-FMT-001"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the lines that break BSH-FMT-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        return [
            Finding(line, 1, detail)
            for line, detail in source.indent_plan.misplaced("FMT-001")
        ]


class Fmt002(_NeedsTree):
    """Closers line up with their opener.

    Closers line up with their opener: fi, done, esac, } and ). elif and
    else line up with their if. ;; lines up with the body of its branch.
    """

    rule_id = "BSH-FMT-002"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the lines that break BSH-FMT-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        return [
            Finding(line, 1, detail)
            for line, detail in source.indent_plan.misplaced("FMT-002")
        ]


def _starts_on_opener_line(block: Node) -> bool:
    return any(node.line == block.line for node in block.body)


def _function_finding(node: Node) -> Finding | None:
    if (
        node.kind == "function"
        and node.body_node.kind == "group"
        and node.body_node.line != node.line
    ):
        return Finding(
            node.body_node.line,
            1,
            "the `{` of a function goes on the line of its name",
        )
    return None


def _group_finding(node: Node) -> Finding | None:
    if node.kind != "group" or (
        node.parent is not None and node.parent.kind == "function"
    ):
        return None
    one_statement_on_one_line = (
        len(node.body) == 1
        and node.close is not None
        and node.close[0] == node.line
    )
    if _starts_on_opener_line(node) and not one_statement_on_one_line:
        return Finding(
            node.line,
            1,
            "a `{ }` group starts on the line after `{` and `}` "
            "is alone on its line",
        )
    return None


def _subshell_finding(node: Node) -> Finding | None:
    if (
        node.kind == "subshell"
        and node.close is not None
        and node.close[0] > node.line
        and _starts_on_opener_line(node)
    ):
        return Finding(
            node.line, 1, "a multi-line `( )` starts on the line after `(`"
        )
    return None


class Fmt003(_NeedsTree):
    """Where braces and parentheses open.

    A function is `name() {` on one line. A { } group, and a ( )
    subshell that spans lines, have nothing after the opener on its
    line. A function body, or a group holding one statement that is all
    on one line, may sit on the line of its brace.
    """

    rule_id = "BSH-FMT-003"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the places that break BSH-FMT-003.

        Where braces and parentheses open: a function's `{` is on the
        line of its name, a `{ }` group starts on the line after `{`
        (unless it is one statement on one line), and a multi-line `( )`
        starts on the line after `(`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        found = [
            _function_finding(node)
            or _group_finding(node)
            or _subshell_finding(node)
            for node in source.outline.walk()
        ]
        return [finding for finding in found if finding is not None]


class Fmt004(_NeedsTree):
    """A continuation line is indented two spaces from its anchor.

    A line that continues a command (after a backslash, or after | &&
    ||) is indented two spaces from the line that anchors it. The
    operator ends the line; it does not start the next. A run of
    operator-first lines is reported once, at its first line.
    """

    rule_id = "BSH-FMT-004"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the lines that break BSH-FMT-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        plan = source.indent_plan
        found = [
            Finding(line, 1, detail + " from the line it continues")
            for line, detail in plan.misplaced("FMT-004")
        ]
        run = 0
        for line, column in sorted(
            plan.operator_events, key=lambda event: event[0]
        ):
            if run and line == run + 1:
                run = line
                continue  # part of a run already reported at its first line
            run = line
            found.append(
                Finding(
                    line,
                    column,
                    "end the line with the operator (`|`, `&&`, "
                    "`||`) instead of starting the next line with "
                    "it",
                )
            )
        return found


# Where the formatter lets a comment sit before a closing line, as
# offsets from that line's indent.
COMMENT_BEFORE = (
    (re.compile(r"(elif|else|fi)\b"), (0, 2)),
    (re.compile(r"(done|\}|\))(\s|;|$)"), (2,)),
    (re.compile(r"esac\b"), (2, 4)),
)


def _fault(comment, plan, lines) -> Finding | None:
    got = plan.leading(comment.line)
    if "\t" in got:
        return None  # LAY-001's
    following = _following_code_line(comment.line, lines)
    base = plan.expected(following) if following is not None else 0
    allowed = [base + offset for offset in _offsets(following, lines)]
    if len(got) not in allowed or got.strip(_SPACE):
        return Finding(
            comment.line,
            1,
            "a comment should be indented like the code under it "
            f"({' or '.join(map(str, allowed))} spaces), found "
            f"{len(got)}",
        )
    return None


def _following_code_line(line: int, lines: list[str]) -> int | None:
    """The next line that is neither blank nor a comment.

    The number of the next line that is neither blank nor a comment, or
    None.

    Args:
        line: The number of the line to look after.
        lines: The lines of the file.

    Returns:
        Its number, or None.
    """
    return next(
        (
            index
            for index in range(line + 1, len(lines) + 1)
            if lines[index - 1].strip()
            and not lines[index - 1].strip().startswith("#")
        ),
        None,
    )


def _offsets(following: int | None, lines: list[str]) -> tuple[int, ...]:
    """The offsets from that line's indent at which a comment may sit.

    The offsets from that line's indent at which a comment may sit.

    Args:
        following: The number of the following code line.
        lines: The lines of the file.

    Returns:
        The offsets.
    """
    if following is None:
        return (0,)
    text = lines[following - 1].lstrip()
    return next(
        (offset for pattern, offset in COMMENT_BEFORE if pattern.match(text)),
        (0,),
    )


class Fmt005(_NeedsTree):
    """A comment line is indented like the code line that follows it.

    A comment on its own line has the indent of the code line that
    follows it. Before a closing line the formatter allows more, and so
    does this rule: before elif, else or fi, the closer's indent or the
    body's; before done, } or ), the body's; before esac, the pattern's
    or the branch body's.
    """

    rule_id = "BSH-FMT-005"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the comments that break BSH-FMT-005.

        A comment on its own line is indented like the code under it, or
        one of the offsets allowed before a closer or branch keyword. A
        comment indented with tabs is LAY-001's.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        faults = [
            _fault(comment, source.indent_plan, source.lines)
            for comment in source.outline.comments
            if comment.own_line
        ]
        return [fault for fault in faults if fault is not None]
