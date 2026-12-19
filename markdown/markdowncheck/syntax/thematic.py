# python-kind: library
"""Thematic breaks: three or more `*`, `-` or `_`, alone on a line."""

__all__ = ["thematic_break"]

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor

_MARKS = ("*", "-", "_")
MINIMUM = 3


def thematic_break(cursor: Cursor) -> tree.ThematicBreak | None:
    """Read a thematic break, whose marks may have spaces among them.

    Args:
        cursor: The line, read as far as the start of the block.

    Returns:
        The thematic break, or None when the line is not one.
    """
    at = cursor.block_start()
    if at is None:
        return None
    mark = cursor.text[at : at + 1]
    # A line is tried once for each container that opens on it, so the
    # rest of the line is read only when a mark is here.
    if mark not in _MARKS:
        return None
    marks = cursor.text[at:].replace(" ", "").replace("\t", "")
    if len(marks) < MINIMUM or marks.strip(mark):
        return None
    return tree.ThematicBreak(cursor.line, at + 1)
