# python-kind: library
"""Turn the bytes of a file into text, and note what the byte rules judge."""

import codecs
from dataclasses import dataclass

__all__ = ["Decoded", "decode"]


@dataclass(frozen=True)
class Decoded:
    """The text of a file and the faults of its bytes.

    Attributes:
        text: The text, without a byte-order mark and with LF line endings.
            It is empty when the bytes are not valid UTF-8.
        valid: True when the bytes are valid UTF-8.
        bom: True when the bytes start with a byte-order mark.
        cr: True when the bytes hold a carriage return.
        null: The (line, column) of the first null byte, or None.
        fault: The (line, column) of the first invalid byte, or None.
    """

    text: str
    valid: bool
    bom: bool
    cr: bool
    null: tuple[int, int] | None
    fault: tuple[int, int] | None


def position(data: bytes, offset: int) -> tuple[int, int]:
    """Give the line and character column of a byte offset.

    Args:
        data: The bytes of the file.
        offset: The offset of a byte, counted from 0.

    Returns:
        The line, counted from 1, and the character column, from 0.
    """
    before = data[:offset]
    line = before.count(b"\n") + 1
    column = len(before.rsplit(b"\n", 1)[-1].decode("utf-8", "ignore"))
    return line, column


def decode(data: bytes) -> Decoded:
    """Decode the bytes of a file. Invalid UTF-8 never raises.

    Args:
        data: The bytes of the file.

    Returns:
        The text and the faults of the bytes.
    """
    bom = data.startswith(codecs.BOM_UTF8)
    body = data[len(codecs.BOM_UTF8):] if bom else data
    cr = b"\r" in body
    null_at = body.find(b"\x00")
    null = position(body, null_at) if null_at >= 0 else None
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as error:
        return Decoded("", False, bom, cr, null, position(body, error.start))
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return Decoded(text, True, bom, cr, null, None)
