# python-kind: library
"""FMT: commands, arrays and case patterns (FMT-006 to FMT-008)."""
from __future__ import annotations

__all__ = ["Fmt006", "Fmt007", "Fmt008", "THEN_OR_DO"]

import bisect
import re
from typing import Iterator

from bashcheck.config import Thresholds
from bashcheck.cstylefor import header_faults
from bashcheck.layout import end_line
from bashcheck.outline.nodes import CaseBranch, Node
from bashcheck.outline.pieces import Part, Word
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.fmt_shared import _SPACE, _NeedsTree
from bashcheck.sources import SourceFile
from bashcheck.spacing import first_difference


_UTF8 = "utf-8"


def _judge(node: Node) -> tuple[bool, list[Finding]]:
    """Judge the continuation lines of one command.

    (whether the command is wrapped, a finding for each continuation
    line that holds more than one argument).

    Args:
        node: The statement.

    Returns:
        Whether it is wrapped, and the findings.
    """
    if node.kind != "simple" or not node.words_:
        return False, []
    everything = node.assigns + node.words_
    first = min(word.line for word in everything)
    if first == max(end_line(word) for word in everything):
        return (
            False,
            [],
        )  # on one line: not wrapped, nothing for this rule to check
    by_line = _continuation_lines(node, first)
    return True, [
        Finding(
            line,
            1,
            "a wrapped command has one argument on each "
            "continuation line (an option and its value count as "
            "one)",
        )
        for line in sorted(by_line)
        if not _one_argument(by_line[line])
    ]


def _continuation_lines(node: Node, first: int) -> dict[int, list[Word]]:
    later = sorted(
        (word for word in node.words_ if word.line != first),
        key=lambda word: word.line,
    )
    lines = [word.line for word in later]
    return {
        line: later[
            bisect.bisect_left(lines, line) : bisect.bisect_right(lines, line)
        ]
        for line in dict.fromkeys(lines)
    }


def _literal_word(word: Word) -> tuple[str, bool]:
    """The text of a wholly literal word, and whether it is one.

    Args:
        word: The word.

    Returns:
        The text and True, or an empty text and False.
    """
    if all(part.kind == "lit" for part in word.parts):
        return word.text, True
    return "", False


def _one_argument(words: list[Word]) -> bool:
    if len(words) == 1:
        return True
    if len(words) == 2:

        option, ok = _literal_word(words[0])
        value, _ = _literal_word(words[1])
        return ok and option.startswith("-") and not value.startswith("-")
    return False


class Fmt006(Rule):
    """A wrapped command has one argument on each continuation line.

    An option and its value count as one.
    """

    rule_id = "BSH-FMT-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-FMT-006.

        In a command wrapped over several lines, each continuation line
        holds one argument; an option and its value count as one.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if source.outline is None:
            return Outcome()
        outcome = Outcome()
        for node in source.outline.walk():
            applies, found = _judge(node)
            outcome.applicable = outcome.applicable or applies
            outcome.findings += found
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


def _first_wrong_space(array: Part) -> int | None:
    """The first wrong space in a one-line array.

    Offset in the array's text of the first wrong space, or None.

    Args:
        array: The array part.

    Returns:
        Its offset in the array's text, or None.
    """
    text, base = array.text, array.start
    edges = [(part.start - base, part.end - base) for part in array.inner]
    if not edges:
        return 1 if text[1:-1] else None
    if edges[0][0] != 1:
        return 1
    wrong = _wrong_gap(text, edges)
    if wrong is not None:
        return wrong
    last_end = edges[-1][1]
    return last_end if last_end != len(text) - 1 else None


def _wrong_gap(text: str, edges: list[tuple[int, int]]) -> int | None:
    """The first gap between elements that is not one space.

    The offset of the first gap between elements that is not one space,
    or None.

    Args:
        text: The array's text.
        edges: The (start, end) offsets of the elements.

    Returns:
        Its offset, or None.
    """
    for index in range(1, len(edges)):
        previous_end, next_start = edges[index - 1][1], edges[index][0]
        gap = text[previous_end:next_start]
        if gap != _SPACE:
            return (
                previous_end + 1
                if gap.startswith(_SPACE) and len(gap) > 1
                else previous_end
            )
    return None


class Fmt007(_NeedsTree):
    """A one-line array is `name=(a b c)`.

    A one-line array is `name=(a b c)`: nothing after `(` or before `)`,
    one space between elements. One finding per line, at the first wrong
    space.
    """

    rule_id = "BSH-FMT-007"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the arrays that break BSH-FMT-007.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """

        found: dict[int, Finding] = {}
        for node in source.outline.walk():
            if node.kind == "simple":
                self._add_findings(node, found)
        return list(found.values())

    def _add_findings(self, node: Node, found: dict[int, Finding]) -> None:
        """Add the first fault of each line of one command's arrays.

        Args:
            node: The command.
            found: The findings by line, added to here.
        """
        for word in node.assigns + node.words_:
            for part in word.parts:
                finding = self._finding(part, found)
                if finding is not None:
                    found[part.line] = finding

    def _finding(
        self, part: Part, found: dict[int, Finding]
    ) -> Finding | None:
        if (
            part.kind != "array"
            or part.last.line != part.line
            or part.line in found
        ):
            return None
        offset = _first_wrong_space(part)
        if offset is None:
            return None
        return Finding(
            part.line,
            part.col + len(part.text[:offset].encode(_UTF8)),
            "write a one-line array as `name=(a b c)`: no space "
            "after `(` or before `)`, one space between elements",
        )


THEN_OR_DO = re.compile(r"[ \t]*(then|do)\b")


def _byte_column(lines: list[str], line: int, index: int) -> int:
    """The 1-based byte column of one character of a line.

    The 1-based byte column of character `index` of a line.

    Args:
        lines: The lines of the file.
        line: The line number.
        index: The character's index in the line.

    Returns:
        The column.
    """
    return len(lines[line - 1][:index].encode(_UTF8)) + 1


def _semicolon_faults(source):
    lines = source.lines
    for line, col in source.outline.semicolons:
        text = lines[line - 1]
        after = text[col:]
        if not THEN_OR_DO.match(after):
            continue
        before = text[: col - 1]
        if before.strip() and before[-1] in " \t":
            yield line, _byte_column(
                lines, line, len(before.rstrip(" \t"))
            ), "no space before `;`"
        if not after.startswith(_SPACE):
            yield line, col + 1, "one space after `;` before `then` or `do`"


def _case_pattern_faults(source):
    for node in source.outline.walk():
        if node.kind == "case":
            yield from _faults_of_a_case(source.lines, node)


def _faults_of_a_case(
    lines: list[str], case: Node
) -> Iterator[tuple[int, int, str]]:
    """The faults in the pattern lists of one `case`.

    Args:
        lines: The lines of the file.
        case: The `case` statement.

    Yields:
        The (line, column, detail) of each fault.
    """
    for branch in case.branches:
        fault = _pattern_fault(lines, branch)
        if fault is not None:
            yield fault


def _pattern_fault(
    lines: list[str], branch: CaseBranch
) -> tuple[int, int, str] | None:
    """A case pattern list that is not written `a | b)`.

    A case pattern list that is not written `a | b)`: (line, column,
    detail), or None.

    Args:
        lines: The lines of the file.
        branch: The case branch.

    Returns:
        The (line, column, detail), or None.
    """
    if branch.paren_pos is None or branch.paren_pos[0] != branch.line:
        return None
    raw = lines[branch.line - 1].encode(_UTF8)
    start = len(raw[: branch.col - 1].decode(_UTF8))
    end = len(raw[: branch.paren_pos[1]].decode(_UTF8))
    actual = lines[branch.line - 1][start:end]
    canonical = " | ".join(pattern.text for pattern in branch.patterns) + ")"
    if actual == canonical:
        return None
    return (
        branch.line,
        _byte_column(
            lines, branch.line, start + first_difference(actual, canonical)
        ),
        "a case pattern list is `a | b)`: no space before `)`, "
        "one space either side of `|`",
    )


class Fmt008(_NeedsTree):
    """Spacing of `; then`, `; do` and case pattern lists.

    In `; then` and `; do`: no space before `;` and one after it. In a
    case pattern list: no space before `)` and one space either side of
    `|`. A `;` that separates commands is LAY-004's. One finding per
    line, at the first fault.
    """

    rule_id = "BSH-FMT-008"

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find the places that break BSH-FMT-008.

        Spacing of `;` before `then` or `do` (none before, one after),
        and of case pattern lists, which are written `a | b)`. One
        finding per line, the earliest.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
        found: dict[int, Finding] = {}
        for line, column, detail in self._faults(source):
            if line not in found or column < found[line].column:
                found[line] = Finding(line, column, detail)
        return list(found.values())

    def _faults(self, source):
        """Every spacing fault, `;` first, then patterns and `for`.

        (line, column, detail) of every fault, the `;` spacing first,
        then case patterns, then the `for` headers.

        Args:
            source: The file being judged.

        Yields:
            The (line, column, detail) of each.
        """
        yield from _semicolon_faults(source)
        yield from _case_pattern_faults(source)
        for rule, offset, detail in header_faults(source):
            if rule == "FMT-008":
                line, column = source.position(offset)
                yield line, column, detail
