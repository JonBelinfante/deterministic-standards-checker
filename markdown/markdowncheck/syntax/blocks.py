# python-kind: library
"""The leaf blocks of CommonMark 0.31.2, read one line at a time.

Each kind of leaf has its own module. This one holds the leaf that is
open and decides what each line does to it, in CommonMark's order of
precedence:

1. An open fenced, indented or HTML block takes the line, or ends.
2. An ATX heading, a fence, an HTML block, a setext underline or a
   thematic break starts, in that order. Each can interrupt a paragraph,
   except an HTML block under condition 7.
3. What is left is a blank line, a line of the open paragraph, the first
   line of an indented code block or the first line of a paragraph.

The three steps are separate methods of `Leaves`, because a block quote
is tried before step 2 and a list item between steps 2 and 3. The
inlines of headings and paragraphs are not read here.
"""

__all__ = ["Leaves", "lines_of", "parse"]

from markdowncheck.syntax import (
    atx,
    fences,
    html_blocks,
    indented,
    thematic,
    tree,
)
from markdowncheck.syntax.cursor import Cursor
from markdowncheck.syntax.paragraphs import OpenParagraph

type _Open = (fences.OpenFence | html_blocks.OpenHtml | indented.OpenIndented)


class Leaves:
    """The leaf blocks of one container, built from its lines in order.

    At most one of a paragraph and another leaf is open at a time.
    """

    def __init__(self) -> None:
        """Start with no blocks."""
        self._blocks: list[tree.Node] = []
        self._leaf: _Open | None = None
        self._paragraph: OpenParagraph | None = None

    @property
    def in_paragraph(self) -> bool:
        """Whether a paragraph is open.

        Returns:
            True when the next line of text would continue a paragraph.
        """
        return self._paragraph is not None

    @property
    def empty(self) -> bool:
        """Whether no block has started.

        Returns:
            True until a line has started a block, open or ended.
        """
        return not (self._blocks or self._leaf or self._paragraph)

    def _end(self) -> None:
        if self._paragraph is not None:
            self._blocks += self._paragraph.finish()
            self._paragraph = None
        if self._leaf is not None:
            self._blocks.append(self._leaf.finish())
            self._leaf = None

    def _open(self, leaf: _Open | None) -> bool:
        if leaf is None:
            return False
        self._end()
        self._leaf = leaf
        if leaf.done:
            self._end()
        return True

    def _add(self, block: tree.Node | None) -> bool:
        if block is None:
            return False
        self._end()
        self._blocks.append(block)
        return True

    def _underline(self, cursor: Cursor) -> bool:
        if self._paragraph is None:
            return False
        heading = self._paragraph.underlined(cursor)
        return self._add(heading)

    def continues(self, cursor: Cursor) -> bool:
        """Give a line to the open code or HTML block, if it takes it.

        Args:
            cursor: The line, read as far as the leaves' container.

        Returns:
            True when the line was taken, and nothing more is to be done
            with it. False when no such block is open, or the line ended
            it.
        """
        if self._leaf is None:
            return False
        taken = self._leaf.feed(cursor)
        if self._leaf.done or not taken:
            self._end()
        return taken

    def starts(self, cursor: Cursor, *, maybe_lazy: bool = False) -> bool:
        """Start a block that comes before a list item in precedence.

        Args:
            cursor: A line that no open code or HTML block took.
            maybe_lazy: True when a paragraph is open in a container
                that the line did not continue, so that the line would
                be a lazy line of it if it started nothing. Like a line
                of an open paragraph, it cannot start an HTML block
                under condition 7.

        Returns:
            True when the line started a block, and nothing more is to
            be done with it.
        """
        in_paragraph = self.in_paragraph or maybe_lazy
        return (
            self._add(atx.heading(cursor))
            or self._open(fences.opening(cursor))
            or self._open(
                html_blocks.opening(cursor, in_paragraph=in_paragraph)
            )
            or self._underline(cursor)
            or self._add(thematic.thematic_break(cursor))
        )

    def text(self, cursor: Cursor) -> None:
        """Read a line that started nothing else.

        Args:
            cursor: A line that no open block took and that `starts`
                refused.
        """
        if cursor.blank:
            self._end()
            return
        if self._paragraph is None:
            if self._open(indented.opening(cursor)):
                return
            self._paragraph = OpenParagraph()
        self._paragraph.add(cursor)

    def feed(self, cursor: Cursor) -> None:
        """Read the next line, all three steps.

        Args:
            cursor: The line, read as far as the leaves' container.
        """
        if not (self.continues(cursor) or self.starts(cursor)):
            self.text(cursor)

    def close(self) -> tuple[tree.Node, ...]:
        """End whatever is open.

        Returns:
            Every block, in document order.
        """
        self._end()
        return tuple(self._blocks)


def lines_of(text: str) -> list[str]:
    """Split a text into its lines, at LF only.

    Args:
        text: The decoded text of a file.

    Returns:
        The lines without their LF. A final LF starts no line.
    """
    lines = text.split("\n")
    if not lines[-1]:
        lines.pop()
    return lines


def parse(text: str) -> tree.Document:
    """Read a document that has no block quotes and no lists.

    Args:
        text: The decoded text of a file, as `decode` gives it.

    Returns:
        The document, whose children are its leaf blocks.
    """
    leaves = Leaves()
    for number, line in enumerate(lines_of(text), start=1):
        leaves.feed(Cursor(number, line))
    return tree.Document(1, 1, children=leaves.close())
