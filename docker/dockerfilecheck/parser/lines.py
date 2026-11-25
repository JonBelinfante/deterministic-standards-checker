"""Physical lines to logical lines (decision 005; design 4.8). One construct: continuations, comments and the escape character.

A logical line is one instruction as written: physical lines joined where one ends in the escape character, with comment
lines and blank lines inside the continuation dropped (as Docker does). Positions map back to the physical line and column.
"""
from bisect import bisect_right
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .errors import ParseError
from .tree import Comment

BLANK = " \t"


@dataclass(frozen=True)
class Logical:
    text: str
    offsets: Tuple[int, ...]      # where each physical segment starts in `text`
    starts: Tuple[Tuple[int, int], ...]   # (line, column) of the first character of each segment
    end_line: int

    def position(self, offset: int) -> Tuple[int, int]:
        """The physical (line, column) of a character of `text`."""
        index = bisect_right(self.offsets, offset) - 1
        line, column = self.starts[index]
        return line, column + (offset - self.offsets[index])

    def tail(self, offset: int) -> "Logical":
        """The same logical line from `offset` on, positions kept."""
        index = bisect_right(self.offsets, offset) - 1
        line, column = self.starts[index]
        offsets = [0]
        starts = [(line, column + (offset - self.offsets[index]))]
        for later in range(index + 1, len(self.offsets)):
            offsets.append(self.offsets[later] - offset)
            starts.append(self.starts[later])
        return Logical(self.text[offset:], tuple(offsets), tuple(starts), self.end_line)


class LineReader:
    def __init__(self, lines: List[str], escape: str, start: int = 0) -> None:
        self.lines = lines
        self.escape = escape
        self.index = start          # the next physical line to read (0-based)
        self.comments: List[Comment] = []

    def _is_skippable(self, raw: str) -> bool:
        stripped = raw.strip(BLANK)
        return not stripped or stripped.startswith("#")

    def next_logical(self) -> Optional[Logical]:
        """The next instruction as one logical line; comments outside an instruction are collected; None at the end."""
        while self.index < len(self.lines):
            stripped = self.lines[self.index].strip(BLANK)
            if not stripped:
                self.index += 1
            elif stripped.startswith("#"):
                self.comments.append(Comment(stripped, self.index + 1))
                self.index += 1
            else:
                return self._read_instruction()
        return None

    def _read_instruction(self) -> Logical:
        parts: List[str] = []
        offsets: List[int] = []
        starts: List[Tuple[int, int]] = []
        offset = 0
        first = True
        while True:
            raw = self.lines[self.index]
            number = self.index + 1
            body = raw.rstrip(BLANK)
            continued = body.endswith(self.escape)
            if continued:
                body = body[:-1]
            if first:
                indent = len(body) - len(body.lstrip(BLANK))
                text, column = body[indent:], indent + 1
            else:
                text, column = body, 1
            offsets.append(offset)
            starts.append((number, column))
            parts.append(text)
            offset += len(text)
            self.index += 1
            first = False
            if not continued:
                return Logical("".join(parts), tuple(offsets), tuple(starts), number)
            while self.index < len(self.lines) and self._is_skippable(self.lines[self.index]):
                self.index += 1
            if self.index >= len(self.lines):
                raise ParseError("a continuation at the end of the file has no next line", number, len(raw.rstrip(BLANK)))

    def take_heredoc(self, delimiter: str, strip_tabs: bool, line: int, column: int) -> Tuple[str, int]:
        """Read the body of a here-document from the next physical lines: (body, first line of the body)."""
        body_line = self.index + 1
        body: List[str] = []
        while self.index < len(self.lines):
            raw = self.lines[self.index]
            self.index += 1
            if (raw.lstrip("\t") if strip_tabs else raw) == delimiter:
                return "\n".join(body), body_line
            body.append(raw)
        raise ParseError("a here-document is not closed", line, column)
