# python-kind: library
"""The FILE rules: encoding, line endings, tabs and trailing space.

FILE-001 and FILE-002 judge a file that is not UTF-8. FILE-003,
FILE-004 and FILE-005 do not (standard decision A7, Markdown
decision 005).
"""

__all__ = [
    "File001",
    "File002",
    "File003",
    "File004",
    "File005",
    "RULES",
]

from collections.abc import Iterator, Sequence
from typing import override

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.syntax import front_matter, tree

TAB = "\t"
LINE_FEED = "\n"
CARRIAGE_RETURN = "\r"
# The only characters that are trailing white space, or that a blank
# line may hold.
SPACE_OR_TAB = " \t"
BYTE_ORDER_MARK = b"\xef\xbb\xbf"
# Two blank lines in a row are one too many.
BLANK_RUN = 2


class File001(base.Rule):
    """MKD-FILE-001: the file is UTF-8 with no byte order mark."""

    rule_id = "MKD-FILE-001"
    judges_unparsed = True

    @override
    def check_source(self, source: Source) -> base.Outcome:
        decoded = source.parsed.decoded
        faults = []
        if decoded.bom:
            faults.append("starts with a byte order mark")
        if decoded.not_utf8:
            faults.append("is not UTF-8")
        if not faults:
            return base.Outcome(True)
        detail = "the file " + " and ".join(faults)
        return base.Outcome(True, (base.Finding(1, 1, detail),))


class File002(base.Rule):
    """MKD-FILE-002: no CR appears in the file."""

    rule_id = "MKD-FILE-002"
    judges_unparsed = True

    @override
    def check_source(self, source: Source) -> base.Outcome:
        place = source.parsed.decoded.first_cr
        if place is None:
            return base.Outcome(True)
        line, column = place
        detail = "the file has a carriage return; this is the first"
        return base.Outcome(True, (base.Finding(line, column, detail),))


def _content_starts(document: tree.Document) -> dict[int, int]:
    """Find where the content of a fenced code block starts on a line.

    A tab that is split between indentation and content is not wholly
    content, so the content starts after it.

    Args:
        document: The tree of the file.

    Returns:
        For each line that is content of a fenced code block, the column
        of the first character that is wholly content.
    """
    found: dict[int, int] = {}
    for node, _ in base.walk(document, (tree.CodeBlock,)):
        content = node.lines if node.form == tree.FENCED else ()
        for line in content:
            found[line.line] = line.column + int(line.split_tab)
    return found


class File003(base.TreeRule):
    """MKD-FILE-003: no tab outside the content of fenced code."""

    rule_id = "MKD-FILE-003"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        starts = _content_starts(document)
        found = []
        for number, text in enumerate(source.lines, start=1):
            end = starts.get(number, len(text) + 1) - 1
            at = text.find(TAB, 0, end)
            if at >= 0:
                detail = "a tab outside the content of a fenced code block"
                found.append(base.Finding(number, at + 1, detail))
        return base.Outcome(True, tuple(found))


def _trailing(lines: Sequence[str]) -> Iterator[base.Finding]:
    """Find the lines that end in a space or a tab.

    Args:
        lines: The lines as written, the CR of a CR LF included.

    Yields:
        A finding at the first character of each trailing run.
    """
    for number, line in enumerate(lines, start=1):
        kept = line.rstrip(SPACE_OR_TAB)
        if kept != line:
            yield base.Finding(
                number, len(kept) + 1, "the line ends in a space or a tab"
            )


def _is_blank(line: str) -> bool:
    # The CR of a CR LF is part of the line ending (Markdown decision
    # 008). Every line asked about here had an LF after it.
    return not line.removesuffix(CARRIAGE_RETURN).strip(SPACE_OR_TAB)


def _ending(lines: Sequence[str], *, terminated: bool) -> list[base.Finding]:
    """Judge how a file that is not empty ends.

    Args:
        lines: The lines as written, the CR of a CR LF included.
        terminated: Whether an LF follows the last line.

    Returns:
        No finding, or the one finding for the ending: a missing final
        newline, or else the first of the blank lines at the end.
    """
    if not terminated:
        detail = "the file does not end with a newline"
        return [base.Finding(len(lines), len(lines[-1]) + 1, detail)]
    kept = _kept_lines(lines)
    if kept == len(lines):
        return []
    return [base.Finding(kept + 1, 1, "the file ends with a blank line")]


class File004(base.Rule):
    """MKD-FILE-004: no trailing white space, and one final newline."""

    rule_id = "MKD-FILE-004"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        # The bytes, not `source.text`: a line that ends in CR LF ends
        # in a CR, so a space before the CR is not trailing.
        text = source.data.removeprefix(BYTE_ORDER_MARK).decode("utf-8")
        if not text:
            return base.Outcome(True)
        lines = text.split(LINE_FEED)
        terminated = text.endswith(LINE_FEED)
        if terminated:
            lines.pop()
        found = [*_trailing(lines), *_ending(lines, terminated=terminated)]
        return base.Outcome(True, tuple(found))


def _kept_lines(lines: Sequence[str]) -> int:
    """Count the lines before the blank lines at the end of the file.

    FILE-004 reports those, so FILE-005 leaves them alone.

    Args:
        lines: The lines of the file, with no line endings.

    Returns:
        The number of lines up to the last one that is not blank.
    """
    kept = len(lines)
    while kept and _is_blank(lines[kept - 1]):
        kept -= 1
    return kept


class File005(base.TreeRule):
    """MKD-FILE-005: no two blank lines in a row outside fenced code."""

    rule_id = "MKD-FILE-005"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        # Front matter is not Markdown, and the content of a fenced
        # code block is not prose: neither is judged.
        skipped = set(_content_starts(document))
        skipped.update(range(1, front_matter.length(source.text) + 1))
        lines = source.lines
        found = []
        run = 0
        for number, text in enumerate(lines[: _kept_lines(lines)], start=1):
            blank = number not in skipped and _is_blank(text)
            run = run + 1 if blank else 0
            if run == BLANK_RUN:
                detail = "a blank line follows another blank line"
                found.append(base.Finding(number, 1, detail))
        return base.Outcome(True, tuple(found))


RULES: tuple[type[base.Rule], ...] = (
    File001,
    File002,
    File003,
    File004,
    File005,
)
