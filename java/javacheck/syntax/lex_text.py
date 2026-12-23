# python-kind: library
"""Read a character, a string or a text block (JLS 3.10.4 to 3.10.6).

Each function gives the end of the literal that starts at an offset of
the translated text, or None when it is malformed or not closed.
"""

__all__ = ["char_end", "string_end", "text_block_end"]

import re

_PLAIN = re.compile(r'[^"\\\r\n]*', re.ASCII)
_BLOCK = re.compile(r'[^"\\]*', re.ASCII)
_SIMPLE = frozenset('btnfrs"\'\\')
_OCTAL = frozenset("01234567")
_FIRST = frozenset("0123")


def _octal(text: str, index: int) -> int:
    """End of an octal escape whose first digit is at index."""
    most = 3 if text[index] in _FIRST else 2
    end = index + 1
    while end < index + most and text[end:end + 1] in _OCTAL:
        end += 1
    return end


def _escape(text: str, index: int, block: bool) -> int | None:
    """End of the escape whose backslash is at index, or None."""
    char = text[index + 1:index + 2]
    if char in _SIMPLE:
        return index + 2
    if char in _OCTAL:
        return _octal(text, index + 1)
    if block and char == "\r":
        return index + 3 if text[index + 2:index + 3] == "\n" else index + 2
    if block and char == "\n":
        return index + 2
    return None


def _quoted(text: str, index: int) -> int | None:
    """End of a one-line string that starts with a quote at index."""
    end = index + 1
    while end is not None:
        end = _PLAIN.match(text, end).end()
        char = text[end:end + 1]
        if char == '"':
            return end + 1
        if char != "\\":
            return None
        end = _escape(text, end, False)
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
    char = text[start:start + 1]
    if char == "\\":
        end = _escape(text, start, False)
    elif char in ("", "'", "\r", "\n") or ord(char) > 0xFFFF:
        return None
    else:
        end = start + 1
    return end + 1 if end is not None and text[end:end + 1] == "'" else None


def _opening(text: str, index: int) -> int | None:
    """End of the opening line of a text block: three quotes, spaces,
    tabs or form feeds, then a line end. None if it is not one."""
    end = index + 3
    while text[end:end + 1] in (" ", "\t", "\x0c"):
        end += 1
    if text[end:end + 2] == "\r\n":
        return end + 2
    return end + 1 if text[end:end + 1] in ("\r", "\n") else None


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
            return end + 3
        char = text[end:end + 1]
        if char == '"':
            end += 1
        elif char == "\\":
            end = _escape(text, end, True)
        else:
            return None
    return None
