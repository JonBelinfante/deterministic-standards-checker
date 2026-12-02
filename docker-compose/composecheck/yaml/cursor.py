# python-kind: library
"""The reading position in the text of a file.

It reads positions only: lines, byte columns, blank and comment lines,
the end of a value, and document markers (design 4.8). No node is built
here. Every error the parser raises goes through `error`, so it carries
the line and column of the position named.
"""

from __future__ import annotations

__all__ = [
    "Cursor",
    "FLOW_SPACE",
    "MAX_DEPTH",
    "at_document_boundary",
    "at_document_end",
    "at_document_marker",
]

from bisect import bisect_right
from typing import NoReturn

from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import MarkList

# The nesting limit (decision 009); the parser is the only place it is
# counted.
MAX_DEPTH = 64
FLOW_SPACE = " \t\n"
BLANKS = " \t"
NEWLINE = "\n"
COMMENT = "#"
BYTE_ORDER_MARK = "﻿"
MARKER = "---"
END_MARKER = "..."


class Cursor:
    """Where the parser is in the text.

    Attributes:
        text: The text.
        size: Its length.
        pos: The index of the next character.
        marks: The marks found so far.
    """

    def __init__(self, text: str) -> None:
        """Start at the beginning of a text.

        Args:
            text: The text.
        """
        self.text = text
        self.size = len(text)
        self.pos = 0
        self.marks = MarkList()
        self._starts = [0] + [
            index + 1 for index, char in enumerate(text) if char == NEWLINE
        ]
        # The content position that the last scan found.
        self._scanned: int | None = None
        self._scanned_indent = 0

    def where(self, pos: int | None = None) -> tuple[int, int]:
        """Give the line and byte column of a position, from 1.

        Args:
            pos: The position; the cursor by default.

        Returns:
            The line and the column.
        """
        at = self.pos if pos is None else pos
        line = bisect_right(self._starts, at)
        start = self._starts[line - 1]
        return line, len(self.text[start:at].encode("utf-8")) + 1

    def indent(self, pos: int | None = None) -> int:
        """Give the column of a position in characters, from 0.

        Args:
            pos: The position; the cursor by default.

        Returns:
            The indentation.
        """
        at = self.pos if pos is None else pos
        line_start = self._starts[bisect_right(self._starts, at) - 1]
        if line_start == 0 and self.text.startswith(BYTE_ORDER_MARK):
            # A byte-order mark is not indentation.
            line_start = 1
        return at - line_start

    def error(self, message: str, pos: int | None = None) -> NoReturn:
        """Stop with a parse error at a position.

        Args:
            message: What is wrong.
            pos: The position; the cursor by default.

        Raises:
            ParseError: Always.
        """
        line, column = self.where(pos)
        raise ParseError(message, line, column)

    def char(self, pos: int | None = None) -> str:
        """Read one character.

        Args:
            pos: The position; the cursor by default.

        Returns:
            The character, or the empty text past the end.
        """
        at = self.pos if pos is None else pos
        return self.text[at] if at < self.size else ""

    def eol(self, pos: int) -> int:
        """Find the end of a line.

        Args:
            pos: A position on the line.

        Returns:
            The index of its line feed, or the end of the text.
        """
        found = self.text.find(NEWLINE, pos)
        return self.size if found == -1 else found

    def after_line(self, pos: int) -> int:
        """Find the start of the next line.

        Args:
            pos: A position on the line.

        Returns:
            The index after its line feed, or the end of the text.
        """
        end = self.eol(pos)
        return end + 1 if end < self.size else self.size

    def skip_spaces(self) -> None:
        """Skip spaces and tabs on this line."""
        self.pos = self._past_blanks(self.pos)

    def _past_blanks(self, pos: int) -> int:
        # The first index at or after `pos` that is not a blank.
        while pos < self.size and self.text[pos] in BLANKS:
            pos += 1
        return pos

    def at_line_end(self) -> bool:
        """Say whether only spaces and a comment remain on this line.

        Returns:
            True when nothing else remains.
        """
        end = self._past_blanks(self.pos)
        if end >= self.size or self.text[end] == NEWLINE:
            return True
        return self.text[end] == COMMENT and end > self.pos

    def end_of_value(self) -> None:
        """End a value: only spaces and a comment may follow it."""
        self.skip_spaces()
        if self.char() == COMMENT:
            self.pos = self.eol(self.pos)
        if self.char() not in ("", NEWLINE):
            self.error("unexpected text after the value")

    def skip_flow_space(self) -> None:
        """Skip blanks and comments inside a flow collection."""
        while self._skip_one_flow_space():
            pass

    def _skip_one_flow_space(self) -> bool:
        # Skip one blank character or one comment, if one is next.
        char = self.char()
        if char and char in FLOW_SPACE:
            self.pos += 1
            return True
        if char != COMMENT:
            return False
        if self.pos and self.text[self.pos - 1] not in FLOW_SPACE:
            return False
        self.pos = self.eol(self.pos)
        return True

    def scan_from(self, start: int) -> int | None:
        """Move to the first content character from a line start.

        Blank and comment lines are skipped. A tab in the indentation of
        a content line is an error.

        Args:
            start: The start of a line.

        Returns:
            The indentation of that line in characters, or None at the
            end.
        """
        line_start = start
        while line_start < self.size:
            first = self._past_blanks(line_start)
            if first >= self.size:
                break
            if self.text[first] == NEWLINE:
                line_start = first + 1
            elif self.text[first] == COMMENT:
                line_start = self.after_line(first)
            else:
                return self._found_content(line_start, first)
        self.pos = self.size
        self._scanned = self.size
        return None

    def _found_content(self, line_start: int, first: int) -> int:
        # Move to the first content character of a line.
        tab = self.text.find("\t", line_start, first)
        if tab != -1:
            self.error("a tab cannot be used for indentation", tab)
        self.pos = first
        self._scanned = first
        self._scanned_indent = first - line_start
        return first - line_start

    def next_content_line(self) -> int | None:
        """Move to the next content line.

        A line already found by an earlier call is not skipped, so a
        parent container can look at the line a child container stopped
        at.

        Returns:
            Its indentation, or None at the end.
        """
        if self.pos >= self.size:
            return None
        if self._scanned == self.pos:
            return self._scanned_indent
        return self.scan_from(self.after_line(self.pos))

    def enter(self, depth: int, pos: int | None = None) -> None:
        """Count one more level of nesting, up to MAX_DEPTH.

        Args:
            depth: The new level.
            pos: Where to report; the cursor by default.
        """
        if depth > MAX_DEPTH:
            self.error(f"the file nests more than {MAX_DEPTH} levels", pos)


def _at_line_marker(cur: Cursor, marker: str) -> bool:
    # True when a line starts at the cursor with the marker, alone.
    at = cur.pos
    starts_line = at == 0 or cur.text[at - 1] == NEWLINE
    after = at + len(marker)
    return (
        starts_line
        and cur.text.startswith(marker, at)
        and (after >= cur.size or cur.text[after] in FLOW_SPACE)
    )


def at_document_marker(cur: Cursor) -> bool:
    """Say whether a document start marker (`---`) is at the cursor.

    Args:
        cur: The cursor.

    Returns:
        True when a line starts here with the marker.
    """
    return _at_line_marker(cur, MARKER)


def at_document_end(cur: Cursor) -> bool:
    """Say whether a document end marker (`...`) is at the cursor.

    Args:
        cur: The cursor.

    Returns:
        True when a line starts here with the marker.
    """
    return _at_line_marker(cur, END_MARKER)


def at_document_boundary(cur: Cursor) -> bool:
    """Say whether a block ends here, at a document marker.

    Args:
        cur: The cursor.

    Returns:
        True at a start or end marker.
    """
    return at_document_marker(cur) or at_document_end(cur)
