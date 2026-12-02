# python-kind: library
"""The reading position: lines, byte columns, blank and comment lines, end of value, and document markers.

Position reading only (design 4.8). No node is built here. Every error the parser raises goes through `error`, so it
carries the line and column of the position named.
"""

from __future__ import annotations

from bisect import bisect_right

from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import MarkList

# the nesting limit (decision 009); the parser is the only place it is
# counted
MAX_DEPTH = 64
FLOW_SPACE = " \t\n"


class Cursor:
    def __init__(self, text: str) -> None:
        self.text = text
        self.size = len(text)
        self.pos = 0
        self.marks = MarkList()
        self._starts = [0] + [
            i + 1 for i, char in enumerate(text) if char == "\n"
        ]
        # the content position the last scan found
        self._scanned: int | None = None
        self._scanned_indent = 0

    # Where we are.

    def where(self, pos: int | None = None) -> tuple:
        """The 1-based line and byte column of a position (default: the cursor)."""
        p = self.pos if pos is None else pos
        line = bisect_right(self._starts, p)
        start = self._starts[line - 1]
        return line, len(self.text[start:p].encode("utf-8")) + 1

    def indent(self, pos: int | None = None) -> int:
        """The indentation of a position: its column in characters, counted from the start of its line (0-based)."""
        p = self.pos if pos is None else pos
        line_start = self._starts[bisect_right(self._starts, p) - 1]
        if line_start == 0 and self.text.startswith("﻿"):
            line_start = 1  # a byte-order mark is not indentation
        return p - line_start

    def error(self, message: str, pos: int | None = None) -> None:
        line, column = self.where(pos)
        raise ParseError(message, line, column)

    def char(self, pos: int | None = None) -> str:
        p = self.pos if pos is None else pos
        return self.text[p] if p < self.size else ""

    def eol(self, pos: int) -> int:
        """The index of the line feed at or after `pos`, or the end of the text."""
        found = self.text.find("\n", pos)
        return self.size if found == -1 else found

    def after_line(self, pos: int) -> int:
        end = self.eol(pos)
        return end + 1 if end < self.size else self.size

    # Within a line.

    def skip_spaces(self) -> None:
        while self.pos < self.size and self.text[self.pos] in " \t":
            self.pos += 1

    def at_line_end(self) -> bool:
        """True when only spaces and a comment remain on this line."""
        j = self.pos
        while j < self.size and self.text[j] in " \t":
            j += 1
        if j >= self.size or self.text[j] == "\n":
            return True
        return self.text[j] == "#" and j > self.pos

    def end_of_value(self) -> None:
        """A value has ended. Only spaces and a comment may follow it on the line."""
        self.skip_spaces()
        if self.char() == "#":
            self.pos = self.eol(self.pos)
        if self.char() not in ("", "\n"):
            self.error("unexpected text after the value")

    def skip_flow_space(self) -> None:
        """Skip spaces, tabs, line feeds and comments inside a flow collection."""
        while True:
            c = self.char()
            if c and c in FLOW_SPACE:
                self.pos += 1
            elif c == "#" and (
                self.pos == 0 or self.text[self.pos - 1] in FLOW_SPACE
            ):
                self.pos = self.eol(self.pos)
            else:
                return

    # Between lines.

    def scan_from(self, start: int) -> int | None:
        """Move to the first content character at or after the line start `start`.

        Blank and comment lines are skipped. Returns the indentation (in characters) of that line, or None at the end.
        A tab in the indentation of a content line is an error.
        """
        text = self.text
        p = start
        while p < self.size:
            line_start = p
            i = p
            while i < self.size and text[i] in " \t":
                i += 1
            if i >= self.size:
                break
            if text[i] == "\n":
                p = i + 1
                continue
            if text[i] == "#":
                p = self.after_line(i)
                continue
            tab = text.find("\t", line_start, i)
            if tab != -1:
                self.error("a tab cannot be used for indentation", tab)
            self.pos = i
            self._scanned = i
            self._scanned_indent = i - line_start
            return i - line_start
        self.pos = self.size
        self._scanned = self.size
        return None

    def next_content_line(self) -> int | None:
        """Move to the next content line, and return its indentation, or None at the end.

        A line already found by an earlier call is not skipped, so a parent container can look at the line a child
        container stopped at.
        """
        if self.pos >= self.size:
            return None
        if self._scanned == self.pos:
            return self._scanned_indent
        return self.scan_from(self.after_line(self.pos))

    def at_document_marker(self) -> bool:
        """True when the cursor is on a line that starts with `---` (a document start marker)."""
        p = self.pos
        starts_line = p == 0 or self.text[p - 1] == "\n"
        after = p + 3
        return (starts_line and self.text.startswith("---", p)
                and (after >= self.size or self.text[after] in " \t\n"))

    def at_document_end(self) -> bool:
        """True when the cursor is on a line that starts with `...` (a document end marker)."""
        p = self.pos
        starts_line = p == 0 or self.text[p - 1] == "\n"
        after = p + 3
        return (starts_line and self.text.startswith("...", p)
                and (after >= self.size or self.text[after] in " \t\n"))

    def at_document_boundary(self) -> bool:
        """True at a document start or end marker: a block ends here."""
        return self.at_document_marker() or self.at_document_end()

    def enter(self, depth: int, pos: int | None = None) -> None:
        """Count one more level of nesting; more than MAX_DEPTH levels is an error."""
        if depth > MAX_DEPTH:
            self.error(f"the file nests more than {MAX_DEPTH} levels", pos)
