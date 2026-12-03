# python-kind: library
"""Text scans that find where a bracketed construct ends.

They read
text and return an offset; they record nothing and raise nothing.
"""
from __future__ import annotations

__all__ = ["arith_end", "balanced_end"]

from bashcheck.outline.kinds import CLOSE


def _skip_quoted(text: str, start: int) -> int | None:
    """Step over a backslash or a quoted string.

    Args:
        text: The text.
        start: Where to look.

    Returns:
        The offset after what it covers, or None if neither starts
        there.
    """
    length = len(text)
    character = text[start]
    if character == "\\":
        return start + 2
    if character == "'":
        close = text.find("'", start + 1)
        return length if close < 0 else close + 1
    if character == '"':
        start += 1
        while start < length and text[start] != '"':
            start += 2 if text[start] == "\\" else 1
        return start + 1
    return None


def balanced_end(text: str, start: int) -> int | None:
    """Find the `)` that matches a `(`.

    Quotes are respected.

    Args:
        text: The text.
        start: Where the `(` is.

    Returns:
        The offset just after the `)`, or None if there is none.
    """
    length = len(text)
    depth, offset = 0, start
    while offset < length:
        skipped = _skip_quoted(text, offset)
        if skipped is not None:
            offset = skipped
            continue
        character = text[offset]
        if character == "(":
            depth += 1
        elif character == CLOSE:
            depth -= 1
            if depth == 0:
                return offset + 1
        offset += 1
    return None


def arith_end(text: str, open_i: int) -> int | None:
    """Find the `))` that closes an arithmetic `((`.

    Args:
        text: The text.
        open_i: Where the `((` is.

    Returns:
        The offset after the `))`, or None if this is not arithmetic.
    """
    length = len(text)
    depth, offset = 2, open_i + 2
    while offset < length:
        skipped = _skip_quoted(text, offset)
        if skipped is not None:
            offset = skipped
            continue
        character = text[offset]
        if character == "(":
            depth += 1
        elif character == CLOSE:
            depth -= 1
            if depth == 1 and text.startswith(CLOSE, offset + 1):
                return offset + 2
            if depth == 0:
                return None
        offset += 1
    return None
