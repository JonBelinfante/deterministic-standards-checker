# python-kind: library
"""Indented code blocks: lines indented four columns or more."""

__all__ = ["OpenIndented", "opening"]

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor

CODE_INDENT = 4


class OpenIndented:
    """An indented code block that is still taking lines.

    Blank lines are held back until a line of code follows them, because
    the blank lines at the end are not part of the block.

    Attributes:
        done: Always False: no line closes the block and belongs to it.
    """

    done = False

    def __init__(self, cursor: Cursor) -> None:
        """Open the block at its first line.

        Args:
            cursor: The first line, which is indented and not blank.
        """
        self._line = cursor.line
        self._column = cursor.indent()[1] + 1
        self._lines = [cursor.past(CODE_INDENT).remainder()]
        self._blank: list[tree.Line] = []

    def feed(self, cursor: Cursor) -> bool:
        """Take the next line, if it is blank or indented far enough.

        Args:
            cursor: The line, read as far as the block's container.

        Returns:
            True when the line was taken. False ends the block.
        """
        content = cursor.past(CODE_INDENT).remainder()
        if cursor.blank:
            self._blank.append(content)
            return True
        if cursor.indent()[0] < CODE_INDENT:
            return False
        self._lines += [*self._blank, content]
        self._blank = []
        return True

    def finish(self) -> tree.CodeBlock:
        """Give the block as it stands.

        Returns:
            The code block, without the blank lines at its end.
        """
        return tree.CodeBlock(
            self._line, self._column, tree.INDENTED, lines=tuple(self._lines)
        )


def opening(cursor: Cursor) -> OpenIndented | None:
    """Read the first line of an indented code block.

    Such a block cannot interrupt a paragraph, which is the caller's to
    see to.

    Args:
        cursor: The line, read as far as the start of the block.

    Returns:
        The open block, or None when the line is blank or not indented
        far enough.
    """
    if cursor.blank or cursor.indent()[0] < CODE_INDENT:
        return None
    return OpenIndented(cursor)
