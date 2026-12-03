# python-kind: library
"""What the readers of words share: what they ask of others, and a run."""
from __future__ import annotations

__all__ = ["Nesting", "PartsReader", "Run"]

from typing import Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.nodes import Node, Part, Word


class Nesting(Protocol):
    """What the word reader asks of the rest of the parser."""

    def substitution(self, start: int) -> list[Node]:
        """After `$(` or `<(`: the statements up to the matching `)`."""

    def backtick(self, text: str, base: int) -> list[Node]:
        """The statements inside backticks; `base` is where the text starts in the file."""

    def fragment_parts(self, text: str, base: int) -> list[Part]:
        """The parts of a stretch of text, such as the inside of `$((..))`."""


class Run:
    """The parts of a word read so far, and the start of the plain text still being collected."""

    def __init__(self, cursor: Cursor) -> None:
        self.cursor = cursor
        self.parts: list[Part] = []
        self.start: int | None = None

    def begin(self, offset: int) -> None:
        """Plain text starts at i, unless some already has."""
        if self.start is None:
            self.start = offset

    def flush(self, upto: int) -> None:
        """Close the plain text collected so far, if any, as a part ending at upto."""
        if self.start is not None and upto > self.start:
            self.parts.append(
                self.cursor.part(
                    "lit", self.start, upto, self.cursor.s[self.start : upto]
                )
            )
        self.start = None


class PartsReader(Protocol):
    """What the dollar and group readers ask of the word reader."""

    def read_word(self, mode: str = "word") -> Word:
        """Read one word at the cursor."""

    def read_parts(self, mode: str) -> list[Part]:
        """Read the parts up to what ends this mode."""
