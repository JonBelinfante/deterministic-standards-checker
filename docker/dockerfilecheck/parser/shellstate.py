# python-kind: library
"""The state that the shell scanner shares with its readers.

The characters it looks for, the place being read, and the words of the
command being read (decision 005; design 4.8).
"""

from __future__ import annotations

__all__ = [
    "AMPERSAND",
    "ARITHMETIC",
    "BACKSLASH",
    "BACKTICK",
    "CLOSE",
    "Cursor",
    "DOLLAR",
    "DOUBLE",
    "NEWLINE",
    "OPERATOR_STARTS",
    "PARENTHESES",
    "PIPE",
    "REDIRECTS",
    "SINGLE",
    "SPACE",
    "SUBSTITUTION",
    "Words",
    "appender",
]

from collections.abc import Callable
from typing import NamedTuple

SPACE = " \t"
OPERATOR_STARTS = ";&|\n"
BACKSLASH = "\\"
SINGLE = "'"
DOUBLE = '"'
BACKTICK = "`"
DOLLAR = "$"
CLOSE = ")"
AMPERSAND = "&"
PIPE = "|"
REDIRECTS = "<>"
PARENTHESES = "()"
NEWLINE = "\n"
SUBSTITUTION = "$("
ARITHMETIC = "$(("


def appender(parts: list[str]) -> Callable[[str, int], None]:
    """Make a function that adds pieces to the parts of a quoted word.

    Args:
        parts: The pieces of the word, which are added to.

    Returns:
        A function that adds a piece and ignores its offset.
    """

    def add(piece: str, offset: int) -> None:
        parts.append(piece)

    return add


class Cursor(NamedTuple):
    """The place being read.

    Attributes:
        char: The character at the index.
        index: The place in the text.
        depth: The level of substitution.
        words: The words being read.
    """

    char: str
    index: int
    depth: int
    words: Words


class Words:
    """The words of the command being read, and where it started.

    Attributes:
        emit: Records a finished command.
        checkpoint: Called at each command, so the time limit is read.
        depth: The level of substitution that the command sits in.
        words: The finished words of the command.
        parts: The pieces of the word being read.
        in_word: Whether a word is being read.
        command_start: The offset of the first word, or -1.
        separator: What came before the command.
    """

    def __init__(
        self,
        emit: Callable[[list[str], int, str, int], None],
        checkpoint: Callable[[], None],
        depth: int,
    ) -> None:
        """Start with no word.

        Args:
            emit: Records a finished command.
            checkpoint: Called at each command.
            depth: The level of substitution that the command sits in.
        """
        self.emit = emit
        self.checkpoint = checkpoint
        self.depth = depth
        self.words: list[str] = []
        self.parts: list[str] = []
        self.in_word = False
        self.command_start = -1
        self.separator = ""

    def add(self, piece: str, offset: int) -> None:
        """Add a piece to the word being read.

        Args:
            piece: The text.
            offset: Where the piece starts in the text.
        """
        if not self.in_word:
            self.in_word = True
            if not self.words:
                self.command_start = offset
        self.parts.append(piece)

    def end_word(self) -> None:
        """Finish the word being read, if there is one."""
        if self.in_word:
            self.words.append("".join(self.parts))
            self.parts.clear()
            self.in_word = False

    def end_command(self, next_separator: str) -> None:
        """Finish the command being read.

        Args:
            next_separator: What comes before the next command.
        """
        self.end_word()
        if self.words:
            self.checkpoint()
            self.emit(
                self.words, self.command_start, self.separator, self.depth
            )
            self.words.clear()
        self.separator = next_separator
