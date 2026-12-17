# python-kind: library
"""The marker of a list item, and the indentation the item gives.

A marker is `-`, `+` or `*`, or one to nine digits and a `.` or a `)`,
and a space, a tab or the end of the line follows it. One to four
columns after the marker belong to it. With five or more, or with
nothing but spaces and tabs left of the line, only one column does.
"""

__all__ = ["Opening", "opening"]

from dataclasses import dataclass
import re

from markdowncheck.syntax.cursor import MAX_INDENT, Cursor

_MARKER = re.compile(
    r"""
    (?: [-+*]                         # a bullet
      | (?P<number>[0-9]{1,9}+) [.)]  # or a number and its delimiter
    )
    (?= [ \t] | \Z )                  # then white space or the end
    """,
    re.ASCII | re.VERBOSE,
)

# This many columns after a marker or more are not all the marker's:
# the item then starts with indented code.
_CODE_GAP = 5

# The only number with which an ordered item can interrupt a paragraph.
_INTERRUPTING_START = 1


@dataclass(frozen=True)
class Opening:
    """The first line of a list item, read as far as its content.

    Attributes:
        at: The index in the line of the marker's first character.
        kind: The bullet character, or the `.` or `)` after the number.
            Items of one list have one kind.
        start: The number of an ordered item. None for a bullet.
        width: The columns by which a later line must be indented to
            belong to the item.
        content: The line, read as far as the item's content.
    """

    at: int
    kind: str
    start: int | None
    width: int
    content: Cursor


def _may_interrupt(start: int | None, spaced: Cursor) -> bool:
    if spaced.blank:
        return False
    return start in {None, _INTERRUPTING_START}


def opening(cursor: Cursor, *, in_paragraph: bool) -> Opening | None:
    """Read the first line of a list item.

    Args:
        cursor: The line, read as far as the start of the block. A line
            that is a thematic break has been taken already.
        in_paragraph: True when the line would otherwise continue a
            paragraph of this same container, which only an item with
            content can interrupt, and an ordered one only at 1.

    Returns:
        The opening, or None when the line starts no list item.
    """
    indent, at = cursor.indent()
    marker = _MARKER.match(cursor.text, at)
    if indent > MAX_INDENT or marker is None:
        return None
    number = marker["number"]
    start = int(number) if number else None
    taken = indent + len(marker.group())
    after = Cursor(
        cursor.line, cursor.text, marker.end(), cursor.column + taken
    )
    spaced = after.past(_CODE_GAP)
    if in_paragraph and not _may_interrupt(start, spaced):
        return None
    gap = spaced.column - after.column
    content = spaced
    if spaced.blank or gap >= _CODE_GAP:
        gap, content = 1, after.past(1)
    return Opening(at, marker.group()[-1], start, taken + gap, content)
