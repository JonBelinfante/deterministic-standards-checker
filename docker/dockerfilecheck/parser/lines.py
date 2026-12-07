# python-kind: library
"""Physical lines to logical lines (decision 005; design 4.8).

One construct: continuations, comments and the escape character.

A logical line is one instruction as written: physical lines joined
where one ends in the escape character, with comment lines and blank
lines inside the continuation dropped (as Docker does). Positions map
back to the physical line and column.
"""

from __future__ import annotations

__all__ = ["BLANK", "LineReader", "Logical"]

from bisect import bisect_right
from dataclasses import dataclass

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.tree import Comment

BLANK = " \t"
COMMENT = "#"
NEWLINE = "\n"


@dataclass(frozen=True)
class Logical:
    """One instruction as written, with its positions.

    Attributes:
        text: The joined text.
        offsets: Where each physical segment starts in `text`.
        starts: The line and column of the first character of each
            segment.
        end_line: The last physical line.
    """

    text: str
    offsets: tuple[int, ...]
    starts: tuple[tuple[int, int], ...]
    end_line: int

    def position(self, offset: int) -> tuple[int, int]:
        """Find the physical place of a character of `text`.

        Args:
            offset: The index of the character.

        Returns:
            The line and the column.
        """
        index = bisect_right(self.offsets, offset) - 1
        line, column = self.starts[index]
        return line, column + (offset - self.offsets[index])

    def tail(self, offset: int) -> Logical:
        """Take the same logical line from an offset on.

        The positions are kept.

        Args:
            offset: The index of the first character to keep.

        Returns:
            The rest of the logical line.
        """
        index = bisect_right(self.offsets, offset) - 1
        line, column = self.starts[index]
        offsets = [0] + [later - offset for later in self.offsets[index + 1:]]
        starts = [(line, column + (offset - self.offsets[index]))]
        starts += self.starts[index + 1:]
        return Logical(
            self.text[offset:], tuple(offsets), tuple(starts), self.end_line
        )


class LineReader:
    """Reads the instructions from the physical lines of a file.

    Attributes:
        lines: The physical lines.
        escape: The escape character.
        index: The next physical line to read, counted from 0.
        comments: The comments found outside instructions.
    """

    def __init__(self, lines: list[str], escape: str, start: int = 0) -> None:
        """Start at a line.

        Args:
            lines: The physical lines.
            escape: The escape character.
            start: The first physical line to read, counted from 0.
        """
        self.lines = lines
        self.escape = escape
        self.index = start
        self.comments: list[Comment] = []

    def next_logical(self) -> Logical | None:
        """Read the next instruction as one logical line.

        Comments outside an instruction are collected.

        Returns:
            The logical line, or None at the end.
        """
        while self.index < len(self.lines):
            stripped = self.lines[self.index].strip(BLANK)
            if not stripped:
                self.index += 1
            elif stripped.startswith(COMMENT):
                self.comments.append(Comment(stripped, self.index + 1))
                self.index += 1
            else:
                return self.read_instruction()
        return None

    def skip_to_continuation(self, number: int, raw: str) -> None:
        """Skip the lines between a continuation and its next line.

        Args:
            number: The line that ends in the escape character.
            raw: That line.

        Raises:
            ParseError: The file ends after the continuation.
        """
        while self.index < len(self.lines):
            stripped = self.lines[self.index].strip(BLANK)
            if stripped and not stripped.startswith(COMMENT):
                return
            self.index += 1
        raise ParseError(
            "a continuation at the end of the file has no next line",
            number,
            len(raw.rstrip(BLANK)),
        )

    def read_instruction(self) -> Logical:
        """Read the physical lines of one instruction.

        Returns:
            The logical line.
        """
        parts: list[str] = []
        offsets: list[int] = []
        starts: list[tuple[int, int]] = []
        offset = 0
        first = True
        continued = True
        number = self.index + 1
        while continued:
            raw = self.lines[self.index]
            number = self.index + 1
            body = raw.rstrip(BLANK)
            continued = body.endswith(self.escape)
            if continued:
                body = body[:-1]
            indent = len(body) - len(body.lstrip(BLANK)) if first else 0
            text = body[indent:]
            offsets.append(offset)
            starts.append((number, indent + 1))
            parts.append(text)
            offset += len(text)
            self.index += 1
            first = False
            if continued:
                self.skip_to_continuation(number, raw)
        return Logical("".join(parts), tuple(offsets), tuple(starts), number)

    def take_heredoc(
        self, delimiter: str, line: int, column: int, *, strip_tabs: bool
    ) -> tuple[str, int]:
        """Read the body of a here-document from the next lines.

        Args:
            delimiter: The word that ends the body.
            line: The line of the opener, for the error.
            column: The column of the opener, for the error.
            strip_tabs: Whether leading tabs are dropped before the
                delimiter is compared.

        Returns:
            The body, and the first line of the body.

        Raises:
            ParseError: The here-document is not closed.
        """
        body_line = self.index + 1
        body: list[str] = []
        while self.index < len(self.lines):
            raw = self.lines[self.index]
            self.index += 1
            if (raw.lstrip("\t") if strip_tabs else raw) == delimiter:
                return NEWLINE.join(body), body_line
            body.append(raw)
        raise ParseError("a here-document is not closed", line, column)
