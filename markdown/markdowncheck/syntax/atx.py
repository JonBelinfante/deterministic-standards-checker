# python-kind: library
"""ATX headings: one to six `#`, then a space, a tab or the end."""

__all__ = ["heading"]

import re

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor

_OPENING = re.compile(r"(#{1,6})(?=[ \t]|\Z)[ \t]*+", re.ASCII)


def _content(rest: str) -> str:
    """Take the closing sequence and the spaces around it away.

    A closing sequence is a run of `#` at the end of the line that
    follows a space or a tab, or that is all there is.

    Args:
        rest: The line after the opening `#`s and the spaces after them.

    Returns:
        The heading text as written.
    """
    written = rest.rstrip(" \t")
    before = written.rstrip("#")
    if not before or before.endswith((" ", "\t")):
        return before.rstrip(" \t")
    return written


def heading(cursor: Cursor) -> tree.Heading | None:
    """Read an ATX heading.

    Args:
        cursor: The line, read as far as the start of the block.

    Returns:
        The heading, or None when the line is not one.
    """
    at = cursor.block_start()
    if at is None:
        return None
    opening = _OPENING.match(cursor.text, at)
    if opening is None:
        return None
    text = _content(cursor.text[opening.end() :])
    lines = (tree.Line(cursor.line, opening.end() + 1, text),) if text else ()
    level = len(opening[1])
    return tree.Heading(cursor.line, at + 1, level, tree.ATX, text, lines)
