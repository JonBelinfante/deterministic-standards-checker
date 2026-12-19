# python-kind: library
"""Setext headings: lines of text over an underline of `=` or of `-`."""

__all__ = ["heading", "underline"]

from collections.abc import Sequence
import re

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor

_UNDERLINE = re.compile(r"(?:=++|-++)[ \t]*+\Z", re.ASCII)
_LEVELS = {"=": 1, "-": 2}


def underline(cursor: Cursor) -> int | None:
    """Read a setext underline.

    Whether it makes a heading depends on the lines before it, which is
    the paragraph's to decide.

    Args:
        cursor: The line, read as far as the start of the block.

    Returns:
        1 for a run of `=`, 2 for a run of `-`, or None when the line is
        not an underline.
    """
    at = cursor.block_start()
    if at is None or not _UNDERLINE.match(cursor.text, at):
        return None
    return _LEVELS[cursor.text[at]]


def heading(level: int, lines: Sequence[tree.Line]) -> tree.Heading:
    """Make the heading that an underline gives the lines above it.

    Args:
        level: The level of the underline.
        lines: The lines of text, at least one, without the spaces and
            tabs at the end of the last.

    Returns:
        The heading, at the first character of its first line.
    """
    first = lines[0]
    text = "\n".join(line.text for line in lines)
    return tree.Heading(
        first.line, first.column, level, tree.SETEXT, text, tuple(lines)
    )
