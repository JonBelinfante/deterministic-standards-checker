# python-kind: library
"""What the readers of words share, and what they ask of others."""
from __future__ import annotations

__all__ = ["Nesting", "PartsReader", "Run"]

from typing import Protocol

from bashcheck.outline.cursor import Cursor
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part, Word


class Nesting(Protocol):
    """What the word reader asks of the rest of the parser."""

    def substitution(self, start: int) -> list[Node]:
        """Parse the statements up to the matching `)`.

        The reading starts after `$(` or `<(`.

        Args:
            start: Where the substitution starts.

        Returns:
            The statements.
        """

    def backtick(self, text: str, base: int) -> list[Node]:
        """Parse the statements inside backticks.

        Args:
            text: The text.
            base: Where the text starts in the file.

        Returns:
            The statements.
        """

    def fragment_parts(self, text: str, base: int) -> list[Part]:
        """Read the parts of a stretch of text.

        An example is the inside of `$((..))`.

        Args:
            text: The text.
            base: Where the text starts in the file.

        Returns:
            The parts.
        """


class Run:
    """The parts of a word read so far.

    Attributes:
        cursor: The cursor.
        parts: The parts.
        start: Where the plain text being collected starts.
    """

    def __init__(self, cursor: Cursor) -> None:
        self.cursor = cursor
        self.parts: list[Part] = []
        self.start: int | None = None

    def begin(self, offset: int) -> None:
        """Start plain text, unless some already has.

        Args:
            offset: Where it starts.
        """
        if self.start is None:
            self.start = offset

    def flush(self, upto: int) -> None:
        """Close the plain text collected so far, if any.

        Args:
            upto: Where the part ends.
        """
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
        """Read one word at the cursor.

        Args:
            mode: How the word is read.

        Returns:
            The word.
        """

    def read_parts(self, mode: str) -> list[Part]:
        """Read the parts up to what ends this mode.

        Args:
            mode: How the text is read.

        Returns:
            The parts.
        """
