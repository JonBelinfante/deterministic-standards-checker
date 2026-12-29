# python-kind: library
"""Translate the Unicode escapes of a Java file (JLS 3.3).

A backslash starts an escape when an even number of raw backslashes
stands directly before it and a "u" follows. Any number of "u" is
allowed, then four hexadecimal digits. The character an escape makes
never starts another escape, and it does not count in a run of
backslashes. Each translated character keeps the raw offset of the
backslash it came from, so that a position is read from the raw text.
A translated surrogate stays one UTF-16 unit, as in Java.
"""

__all__ = ["Translated", "translate"]

from dataclasses import dataclass

from javacheck.syntax.ascii import HEX_DIGITS

_ESCAPE_DIGITS = 4
_HEX_BASE = 16


@dataclass(frozen=True)
class Translated:
    """The text after the translation of its Unicode escapes.

    Attributes:
        text: The translated text. When an escape is malformed it holds
            only the characters before it.
        offsets: The raw offset of each character of the text, and one
            more: the raw offset where the text ends, which is the
            offset of the malformed escape, or the raw length. So the
            raw end of the characters from a to b is offsets[b].
        error: The raw offset of the backslash of the first malformed
            escape, or None.
    """

    text: str
    offsets: tuple[int, ...]
    error: int | None


def _escape(raw: str, start: int) -> tuple[str, int] | None:
    # Read the escape whose backslash is at start, or None if malformed.
    index = start + 1
    while index < len(raw) and raw[index] == "u":
        index += 1
    digits = raw[index : index + _ESCAPE_DIGITS]
    if len(digits) < _ESCAPE_DIGITS or any(
        digit not in HEX_DIGITS for digit in digits
    ):
        return None
    return chr(int(digits, _HEX_BASE)), index + _ESCAPE_DIGITS


def translate(raw: str) -> Translated:
    """Translate the Unicode escapes of a text, without a raise.

    Args:
        raw: The decoded text of a file, with its CR characters kept.

    Returns:
        The translated text, the raw offset of every character and the
        raw offset of the first malformed escape, if any.
    """
    if "\\u" not in raw:
        return Translated(raw, tuple(range(len(raw) + 1)), None)
    chars: list[str] = []
    offsets: list[int] = []
    index = 0
    run = 0
    while index < len(raw):
        char = raw[index]
        if char == "\\" and run % 2 == 0 and raw.startswith("u", index + 1):
            found = _escape(raw, index)
            if found is None:
                offsets.append(index)
                return Translated("".join(chars), tuple(offsets), index)
            chars.append(found[0])
            offsets.append(index)
            index = found[1]
            run = 0
            continue
        run = run + 1 if char == "\\" else 0
        chars.append(char)
        offsets.append(index)
        index += 1
    offsets.append(len(raw))
    return Translated("".join(chars), tuple(offsets), None)
