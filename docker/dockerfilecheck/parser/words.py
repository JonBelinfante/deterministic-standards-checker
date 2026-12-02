# python-kind: library
"""Split the arguments of ENV, ARG, LABEL and EXPOSE into words.

It splits at blanks, and reads quotes and backslashes. It reads nothing
else: no operators and no substitution.
"""

from __future__ import annotations

__all__ = ["split_words"]

SPACE = " \t"
BACKSLASH = "\\"
SINGLE = "'"
DOUBLE = '"'
QUOTES = SINGLE + DOUBLE


def single_quoted(text: str, start: int, word: list[str]) -> int:
    """Add what is inside single quotes to the word.

    Args:
        text: The text.
        start: The index of the opening quote.
        word: The pieces of the word so far, which is added to.

    Returns:
        The index after the closing quote.
    """
    end = text.find(SINGLE, start + 1)
    end = len(text) if end < 0 else end
    word.append(text[start + 1:end])
    return end + 1


def double_quoted(text: str, start: int, word: list[str]) -> int:
    """Add what is inside double quotes to the word.

    A backslash takes the next character.

    Args:
        text: The text.
        start: The index just after the opening quote.
        word: The pieces of the word so far, which is added to.

    Returns:
        The index after the closing quote.
    """
    length = len(text)
    index = start
    while index < length and text[index] != DOUBLE:
        if text[index] == BACKSLASH and index + 1 < length:
            index += 1
        word.append(text[index])
        index += 1
    return index + 1


def quoted(text: str, start: int, word: list[str]) -> int:
    """Add the quoted text that starts at an index.

    Args:
        text: The text.
        start: The index of the opening quote.
        word: The pieces of the word so far, which is added to.

    Returns:
        The index after the closing quote.
    """
    if text[start] == SINGLE:
        return single_quoted(text, start, word)
    return double_quoted(text, start + 1, word)


def split_words(text: str) -> list[str]:
    """Split a line of ENV, ARG, LABEL or EXPOSE into words.

    `A="b c" d` is two words, `A=b c` and `d`.

    Args:
        text: The arguments of the instruction.

    Returns:
        The words.
    """
    words: list[str] = []
    word: list[str] = []
    started = False
    index, length = 0, len(text)
    while index < length:
        char = text[index]
        if char in SPACE:
            if started:
                words.append("".join(word))
                word, started = [], False
            index += 1
        elif char == BACKSLASH and index + 1 < length:
            word.append(text[index + 1])
            started = True
            index += 2
        elif char in QUOTES:
            index, started = quoted(text, index, word), True
        else:
            word.append(char)
            started = True
            index += 1
    if started:
        words.append("".join(word))
    return words
