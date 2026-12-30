# python-kind: library
"""Turn the bytes of a file into text and a table of lines.

Lines end at CR, LF and CR LF, as in the Java Language Specification
(Java decision 013). Columns count code points of the raw line, from 1,
and a byte order mark is not counted. The text keeps its CR characters,
so that a raw offset stays a raw offset. Nothing here reads Unicode
data.
"""

__all__ = ["Decoded", "Lines", "decode"]

import bisect
import codecs
from dataclasses import dataclass
import re

_UTF_8 = "utf-8"

_END = re.compile(r"\r\n|\r|\n", re.ASCII)
# C0 controls except tab, LF and CR, then DEL and the C1 controls.
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", re.ASCII)


@dataclass(frozen=True)
class Lines:
    """The lines of a text.

    Attributes:
        starts: The offset of the first character of each line. There
            is always a first line, and a line after the last end.
        ends: The end of each line: "\\n", "\\r", "\\r\\n", or "" for
            the last line when the text does not end with a line end.
    """

    starts: tuple[int, ...]
    ends: tuple[str, ...]

    def position(self, offset: int) -> tuple[int, int]:
        """Give the line and column of an offset of the text.

        Args:
            offset: A position in the text, counted from 0.

        Returns:
            The line and the column, both counted from 1.
        """
        index = bisect.bisect_right(self.starts, offset) - 1
        return index + 1, offset - self.starts[index] + 1


@dataclass(frozen=True)
class Decoded:
    """The text of a file and the faults of its bytes.

    Attributes:
        text: The text without a byte order mark, with its CR
            characters kept. It is empty when the bytes are not UTF-8.
        valid: True when the bytes are valid UTF-8.
        bom: True when the bytes start with a byte order mark.
        lines: The table of lines. When the bytes are not UTF-8 it is
            made from the bytes, each invalid sequence being one column.
        cr: The (line, column) of the first CR, or None.
        null: The (line, column) of the first null character, or None.
        control: The (line, column) of the first control character
            other than LF, CR and tab, or None. A null is one.
        fault: The (line, column) of the first invalid byte, or None.
    """

    text: str
    valid: bool
    bom: bool
    lines: Lines
    cr: tuple[int, int] | None
    null: tuple[int, int] | None
    control: tuple[int, int] | None
    fault: tuple[int, int] | None


def _lines(text: str) -> Lines:
    starts = [0]
    ends = []
    for found in _END.finditer(text):
        ends.append(found.group())
        starts.append(found.end())
    ends.append("")
    return Lines(tuple(starts), tuple(ends))


def _first(lines: Lines, offset: int) -> tuple[int, int] | None:
    return lines.position(offset) if offset >= 0 else None


def _first_control(lines: Lines, text: str) -> tuple[int, int] | None:
    found = _CONTROL.search(text)
    return lines.position(found.start()) if found else None


def decode(data: bytes) -> Decoded:
    """Decode the bytes of a file, whatever they are.

    Invalid UTF-8 never raises.

    Args:
        data: The bytes of the file.

    Returns:
        The text, the table of lines and the faults of the bytes.
    """
    bom = data.startswith(codecs.BOM_UTF8)
    body = data[len(codecs.BOM_UTF8) :] if bom else data
    valid = True
    fault = None
    try:
        text = body.decode(_UTF_8)
    except UnicodeDecodeError as error:
        valid = False
        text = body.decode(_UTF_8, "replace")
        fault = len(body[: error.start].decode(_UTF_8, "replace"))
    lines = _lines(text)
    return Decoded(
        text if valid else "",
        valid,
        bom,
        lines,
        _first(lines, text.find("\r")),
        _first(lines, text.find("\x00")),
        _first_control(lines, text),
        _first(lines, fault if fault is not None else -1),
    )
