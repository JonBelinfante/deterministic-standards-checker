# python-kind: library
"""Paragraphs, and what their lines turn out to be.

The lines of an open paragraph may start with link reference
definitions, and the rest may become a setext heading. Both are settled
when the paragraph ends or meets an underline.
"""

__all__ = ["OpenParagraph"]

from markdowncheck.syntax import definitions, setext, tree
from markdowncheck.syntax.cursor import Cursor


def _trimmed(lines: list[tree.Line]) -> tuple[tree.Line, ...]:
    """Take the spaces and tabs from the end of the last line.

    Args:
        lines: The lines of the content, at least one.

    Returns:
        The lines, the last without its trailing spaces and tabs.
    """
    last = lines[-1]
    text = last.text.rstrip(" \t")
    return (*lines[:-1], tree.Line(last.line, last.column, text))


class OpenParagraph:
    """A paragraph that is still taking lines."""

    def __init__(self) -> None:
        """Open a paragraph with no lines yet."""
        self._lines: list[tree.Line] = []
        self._definitions: list[tree.LinkDefinition] = []

    def add(self, cursor: Cursor) -> None:
        """Take a line of text, without its indentation.

        Args:
            cursor: The line, read as far as the paragraph's container.
                It is not blank.
        """
        at = cursor.indent()[1]
        self._lines.append(tree.Line(cursor.line, at + 1, cursor.text[at:]))

    def _peel(self) -> None:
        found, used = definitions.take(self._lines)
        self._definitions += found
        del self._lines[:used]

    def underlined(self, cursor: Cursor) -> tree.Heading | None:
        """Make a setext heading of the paragraph, if a line allows it.

        An underline reads the definitions out of the paragraph first.
        When nothing is left there is no heading: the paragraph stays
        open, and the underline is read as any other line.

        Args:
            cursor: The line that may be an underline.

        Returns:
            The heading, whose lines are no longer the paragraph's, or
            None when the line makes none.
        """
        level = setext.underline(cursor)
        if level is None:
            return None
        self._peel()
        if not self._lines:
            return None
        heading = setext.heading(level, _trimmed(self._lines))
        self._lines = []
        return heading

    def finish(self) -> tuple[tree.Node, ...]:
        """End the paragraph.

        Returns:
            Its link reference definitions, then the paragraph itself if
            any line is left after them.
        """
        self._peel()
        if not self._lines:
            return tuple(self._definitions)
        lines = _trimmed(self._lines)
        first = lines[0]
        paragraph = tree.Paragraph(first.line, first.column, lines)
        return (*self._definitions, paragraph)
