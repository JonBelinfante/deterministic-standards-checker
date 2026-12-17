# python-kind: library
"""The projection that two readings of one input are compared on.

Both the parser's tree and cmark's are reduced to a list of `Block`
(Markdown decision 007). What one side gives differently for every file
is levelled where that side is projected, and `oracle_known.PROJECTED`
names each such difference with its reason.
"""

__all__ = [
    "AUTOLINK",
    "CLOSED",
    "CODE",
    "CODE_BLOCK",
    "ENCODING",
    "HEADING",
    "HOLDERS",
    "HTML",
    "IMAGE",
    "LINK",
    "LIST",
    "PARAGRAPH",
    "TEXT",
    "WITH_INLINES",
    "Block",
    "NotRunError",
    "Place",
    "bullet",
    "character",
    "heading",
    "joined",
    "ordered",
    "readable",
    "rest",
]

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
import itertools

ENCODING = "utf-8"
# The kinds of block that are named more than once, as cmark's XML
# names them.
CODE_BLOCK = "code_block"
HEADING = "heading"
LIST = "list"
PARAGRAPH = "paragraph"
WITH_INLINES = frozenset({HEADING, PARAGRAPH})
# The kinds of inline, as the projection names them.
AUTOLINK = "autolink"
CODE = "code"
HTML = "html"
IMAGE = "image"
LINK = "link"
TEXT = "text"
HOLDERS = frozenset({IMAGE, LINK})
CLOSED = "end of "
# What text may hold and still count as none: the delimiters of
# emphasis, the backslash of a hard line break, and white space.
_NO_TEXT = " \t\n*_\\"

type Place = tuple[int, int]


class NotRunError(Exception):
    """Nothing can be compared, for the reason the message gives."""


@dataclass(frozen=True)
class Block:
    """One block of either tree, as the two are compared.

    Attributes:
        depth: How many blocks it is inside, the document not counted.
        kind: The name that cmark's XML gives its kind of block.
        detail: The level and form of a heading, or the bullet or start
            number of a list. Empty for any other block.
        line: The line it starts at.
        column: The column it starts at, in code points.
        marker: The character of the source at that place.
        inlines: The kinds of its inlines, in order. Empty for a block
            that is no paragraph and no heading.
    """

    depth: int
    kind: str
    detail: str
    line: int
    column: int
    marker: str
    inlines: tuple[str, ...] = ()


def heading(level: object, form: str) -> str:
    """Give the detail of a heading.

    Args:
        level: The level, 1 to 6.
        form: `atx` or `setext`.

    Returns:
        The detail.
    """
    return f"level {level} {form}"


def bullet(marker: str) -> str:
    """Give the detail of a bullet list.

    Args:
        marker: The bullet character.

    Returns:
        The detail.
    """
    return f"bullet {marker}"


def ordered(start: object) -> str:
    """Give the detail of an ordered list.

    Args:
        start: The number of the list's first item.

    Returns:
        The detail.
    """
    return f"ordered from {start}"


def readable(text: str) -> list[str]:
    """Split a text into the lines that places are read from.

    Args:
        text: The decoded text of an input.

    Returns:
        Its lines, with U+FFFD for each U+0000, as cmark has them.
    """
    return text.replace("\0", "\N{REPLACEMENT CHARACTER}").split("\n")


def rest(lines: Sequence[str], place: Place) -> str:
    """Give the source from one place to the end of its line.

    Args:
        lines: The lines of the source.
        place: The line and the column, both counted from 1.

    Returns:
        The characters from that place, or nothing when the source has
        no such line.
    """
    line, column = place
    if not 0 < line <= len(lines):
        return ""
    return lines[line - 1][column - 1 :]


def character(lines: Sequence[str], place: Place) -> str:
    """Give the character of the source at one place.

    Args:
        lines: The lines of the source.
        place: The line and the column, both counted from 1.

    Returns:
        The character, or nothing when the source has none there.
    """
    return rest(lines, place)[:1]


def joined(items: Iterable[tuple[str, str]]) -> tuple[str, ...]:
    """Give the kinds of some inlines, with adjacent text as one.

    Args:
        items: Each inline in order: its kind, and for text the
            characters.

    Returns:
        The kinds. A run of text is one `text`, or nothing when it holds
        only white space, `*`, `_` and backslashes.
    """
    kinds: list[str] = []
    runs = itertools.groupby(items, key=lambda item: item[0] == TEXT)
    for is_text, run in runs:
        if not is_text:
            kinds += [kind for kind, _ in run]
        elif "".join(text for _, text in run).strip(_NO_TEXT):
            kinds.append(TEXT)
    return tuple(kinds)
