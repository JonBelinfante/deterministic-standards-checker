# python-kind: library
"""The marker of a block quote: `>`, and a column of space after it."""

__all__ = ["after_marker"]

from markdowncheck.syntax.cursor import Cursor


def after_marker(cursor: Cursor) -> Cursor | None:
    """Read a block quote marker, on a first line or a later one.

    The marker may be indented up to three columns. One column of a
    space or a tab after it belongs to the marker.

    Args:
        cursor: The line, read as far as the quote's own container.

    Returns:
        The cursor at the start of the quote's content on this line, or
        None when no marker is here.
    """
    at = cursor.block_start()
    if at is None or not cursor.text.startswith(">", at):
        return None
    column = cursor.column + cursor.indent()[0] + 1
    return Cursor(cursor.line, cursor.text, at + 1, column).past(1)
