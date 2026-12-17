# python-kind: library
"""A place in one line of the file, with tab stops of four.

A position in the tree counts code points, and a tab is one (C2). Where
indentation decides structure, CommonMark reads a tab as spaces up to
the next multiple of four. A cursor holds both counts, so a block can
be read at any place in a line, the middle of a tab included.
"""

from __future__ import annotations

__all__ = ["Cursor"]

from dataclasses import dataclass, field

from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import tree

TAB_STOP = 4

# A block may be indented this far. One column more is indented code.
MAX_INDENT = 3


def _after(character: str, column: int) -> int:
    """Give the column that follows a space or a tab.

    Args:
        character: A space or a tab.
        column: The column at which it stands, tabs expanded, from 0.

    Returns:
        The next column, or the next tab stop.
    """
    if character == "\t":
        return column + TAB_STOP - column % TAB_STOP
    return column + 1


@dataclass(frozen=True)
class Cursor:
    """One line of the file, read as far as a place in it.

    Attributes:
        line: The number of the line, from 1.
        text: The whole line as written, with no line ending.
        offset: The index in `text` of the first character not yet read.
            A tab that has been read in part is not yet read.
        column: The column reached, tabs expanded, counted from 0.
        split: True when the character at `offset` is a tab that has
            been read in part. It follows from the other attributes, so
            it takes no part in a comparison.
    """

    line: int
    text: str
    offset: int = 0
    column: int = 0
    split: bool = field(default=False, compare=False)

    def indent(self) -> tuple[int, int]:
        """Measure the spaces and tabs from here.

        Returns:
            How many columns they fill, tabs expanded, and the index in
            `text` of the first character after them.
        """
        at, column = self.offset, self.column
        while at < len(self.text) and self.text[at] in chars.SPACE_OR_TAB:
            column = _after(self.text[at], column)
            at += 1
        return column - self.column, at

    @property
    def blank(self) -> bool:
        """Whether only spaces and tabs are left of the line.

        Returns:
            True for a blank line, and for a line with nothing left.
        """
        return self.indent()[1] == len(self.text)

    def block_start(self) -> int | None:
        """Find where a block that is not indented code would start.

        Returns:
            The index in `text` of the first character after the
            indentation, or None when the indentation is too deep.
        """
        width, at = self.indent()
        return at if width <= MAX_INDENT else None

    def past(self, columns: int) -> Cursor:
        """Read over indentation, up to a number of columns.

        Reading stops early at a character that is neither a space nor a
        tab. When the last column is inside a tab, the tab stays unread.

        Args:
            columns: The most columns to read.

        Returns:
            The cursor after the indentation that was read.
        """
        at, column, limit = self.offset, self.column, self.column + columns
        while column < limit and at < len(self.text):
            character = self.text[at]
            if character not in chars.SPACE_OR_TAB:
                break
            following = _after(character, column)
            if following > limit:
                return Cursor(self.line, self.text, at, limit, split=True)
            at, column = at + 1, following
        if column == self.column:
            return self
        return Cursor(self.line, self.text, at, column)

    def remainder(self) -> tree.Line:
        """Give what is left of the line, as a block holds it.

        Returns:
            The characters from `offset`, with the column of the file at
            which they start.
        """
        rest = self.text[self.offset :]
        return tree.Line(self.line, self.offset + 1, rest, self.split)
