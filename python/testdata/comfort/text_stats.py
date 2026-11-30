# python-kind: library
"""Count the lines, words and characters of a text."""

__all__ = ["TextStats", "count_words", "describe", "measure", "preview"]

import re
from dataclasses import dataclass

MAX_PREVIEW = 20
WORD = re.compile(r"[A-Za-z0-9_']+")


@dataclass(frozen=True)
class TextStats:
    """The size of a text.

    Attributes:
        lines: The number of lines.
        words: The number of words.
        characters: The number of characters.
    """

    lines: int
    words: int
    characters: int


def count_words(text: str) -> int:
    """Count the words in a text.

    Args:
        text: The text to count.

    Returns:
        The number of words. Punctuation does not make a word.
    """
    return len(WORD.findall(text))


def measure(text: str) -> TextStats:
    """Measure a text.

    Args:
        text: The text to measure.

    Returns:
        Its lines, words and characters.
    """
    return TextStats(len(text.splitlines()), count_words(text), len(text))


def describe(stats: TextStats) -> str:
    """Describe the size of a text in one line.

    Args:
        stats: The size, from `measure`.

    Returns:
        A sentence such as "2 lines, 3 words, 14 characters".
    """
    return (
        f"{stats.lines} lines, {stats.words} words, "
        f"{stats.characters} characters"
    )


def preview(text: str, limit: int = MAX_PREVIEW) -> str:
    """Cut a text to a limit, and mark the cut.

    Args:
        text: The text to show.
        limit: The most characters to keep.

    Returns:
        The text, or its first characters followed by three dots.
    """
    if len(text) <= limit:
        return text
    return text[:limit] + "..."
