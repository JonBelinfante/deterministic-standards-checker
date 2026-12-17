# python-kind: library
"""Turn the bytes of a file into text, and note the faults of its bytes.

Lines end at LF. A CR directly before an LF is removed and any other CR
stays an ordinary character of its line (Markdown decision 008). A byte
order mark at the start is removed before anything is counted or parsed
(standard decisions A7 and C2).
"""

__all__ = ["Decoded", "decode"]

import codecs
from dataclasses import dataclass


@dataclass(frozen=True)
class Decoded:
    """The text of a file and the faults of its bytes.

    Attributes:
        text: The text, without a byte order mark and without the CR of
            each CR LF. It is empty when the bytes are not UTF-8.
        bom: True when the bytes start with a byte order mark.
        not_utf8: True when the bytes are not valid UTF-8.
        first_cr: The line and column of the first CR, both counted
            from 1, or None. A CR of a CR LF counts.
    """

    text: str
    bom: bool
    not_utf8: bool
    first_cr: tuple[int, int] | None


def _place(before: str | bytes, line_feed: str | bytes) -> tuple[int, int]:
    """Give the line and column of what follows the start of a file.

    Args:
        before: Everything before the character, as text or as bytes.
        line_feed: An LF of the same type as `before`.

    Returns:
        The line and the column, both counted from 1.
    """
    line = before.count(line_feed) + 1
    column = len(before) - before.rfind(line_feed)
    return line, column


def _of_text(body: str, *, bom: bool) -> Decoded:
    """Describe a file that is UTF-8.

    Args:
        body: The text as decoded, without a byte order mark.
        bom: True when the bytes started with a byte order mark.

    Returns:
        The text with each CR LF as LF, and the place of the first CR.
    """
    at = body.find("\r")
    first_cr = _place(body[:at], "\n") if at >= 0 else None
    return Decoded(body.replace("\r\n", "\n"), bom, False, first_cr)


def _of_bytes(body: bytes, *, bom: bool) -> Decoded:
    """Describe a file that is not UTF-8.

    Such a file has no code points to count, so each byte is one column.

    Args:
        body: The bytes, without a byte order mark.
        bom: True when the bytes started with a byte order mark.

    Returns:
        No text, and the place of the first CR byte.
    """
    at = body.find(b"\r")
    first_cr = _place(body[:at], b"\n") if at >= 0 else None
    return Decoded("", bom, True, first_cr)


def decode(data: bytes) -> Decoded:
    """Decode the bytes of a file.

    Bytes that are not UTF-8 never raise. They give a result that says
    so.

    Args:
        data: The bytes of the file.

    Returns:
        The text and the faults of the bytes.
    """
    bom = data.startswith(codecs.BOM_UTF8)
    body = data.removeprefix(codecs.BOM_UTF8)
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return _of_bytes(body, bom=bom)
    return _of_text(text, bom=bom)
