# python-kind: library
"""Read a character, a string or a text block (JLS 3.10.4 to 3.10.6).

Each function gives the end of the literal that starts at an offset of
the translated text, or None when it is malformed or not closed.
"""

__all__ = ["char_end", "string_end", "text_block_end"]

import re

_LONG_OCTAL = 3
_SHORT_OCTAL = 2
_QUOTES = 3
_BMP_END = 0xFFFF

_BACKSLASH = "\\"
_CR = "\r"
_NEWLINE = "\n"

_PLAIN = re.compile(r'[^"\\\r\n]*', re.ASCII)
_BLOCK = re.compile(r'[^"\\]*', re.ASCII)
_SIMPLE = frozenset("btnfrs\"'\\")
_OCTAL = frozenset("01234567")
_FIRST = frozenset("0123")


def _octal(text: str, index: int) -> int:
    # End of an octal escape whose first digit is at index.
    most = _LONG_OCTAL if text[index] in _FIRST else _SHORT_OCTAL
    end = index + 1
    while end < index + most and text[end : end + 1] in _OCTAL:
        end += 1
    return end


def _line_escape(text: str, index: int, char: str) -> int | None:
    # End of an escape of a text block that joins two lines, or None.
    if char == _CR:
        return (
            index + _QUOTES
            if text.startswith(_NEWLINE, index + 2)
            else index + 2
        )
    return index + 2 if char == _NEWLINE else None


def _escape(text: str, index: int, *, block: bool) -> int | None:
    # End of the escape whose backslash is at index, or None.
    char = text[index + 1 : index + 2]
    if char in _SIMPLE:
        return index + 2
    if char in _OCTAL:
        return _octal(text, index + 1)
    return _line_escape(text, index, char) if block else None


def _quoted(text: str, index: int) -> int | None:
    # End of a one-line string that starts with a quote at index.
    end = index + 1
    while end is not None:
        end = _PLAIN.match(text, end).end()
        char = text[end : end + 1]
        if char == '"':
            return end + 1
        if char != _BACKSLASH:
            return None
        end = _escape(text, end, block=False)
    return None


def string_end(text: str, index: int) -> int | None:
    """Read a string literal.

    Args:
        text: The translated text.
        index: The offset of the opening double quote.

    Returns:
        The offset after the closing quote, or None.
    """
    return _quoted(text, index)


def char_end(text: str, index: int) -> int | None:
    """Read a character literal: one character or one escape.

    Args:
        text: The translated text.
        index: The offset of the opening single quote.

    Returns:
        The offset after the closing quote, or None. A character past
        the Basic Multilingual Plane is two Java characters, so None.
    """
    start = index + 1
    char = text[start : start + 1]
    if char in ("", "'", _CR, _NEWLINE) or ord(char) > _BMP_END:
        return None
    end = start + 1
    if char == _BACKSLASH:
        end = _escape(text, start, block=False)
    return end + 1 if end is not None and text.startswith("'", end) else None


def _opening(text: str, index: int) -> int | None:
    # End of the opening line of a text block: three quotes, spaces,
    # tabs or form feeds, then a line end. None if it is not one.
    end = index + _QUOTES
    while text[end : end + 1] in (" ", "\t", "\x0c"):
        end += 1
    if text.startswith("\r\n", end):
        return end + 2
    return end + 1 if text[end : end + 1] in (_CR, _NEWLINE) else None


def text_block_end(text: str, index: int) -> int | None:
    """Read a text block.

    Args:
        text: The translated text.
        index: The offset of the first of the three opening quotes.

    Returns:
        The offset after the closing three quotes, or None.
    """
    end = _opening(text, index)
    while end is not None:
        end = _BLOCK.match(text, end).end()
        if text.startswith('"""', end):
            return end + _QUOTES
        char = text[end : end + 1]
        if char == '"':
            end += 1
        elif char == _BACKSLASH:
            end = _escape(text, end, block=True)
        else:
            return None
    return None
