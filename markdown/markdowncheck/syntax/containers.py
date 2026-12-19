# python-kind: library
"""Block quotes, lists and list items, and the leaf blocks inside them.

The open containers are a stack, the document at the bottom (Markdown
decision 010). Each line of the file is read in three steps:

1. The open containers read their markers or their indentation, from
   the bottom up, as far as the first that the line does not continue.
2. New blocks start where that left off. A block quote comes first,
   then the leaves that `Leaves.starts` knows, then a list item. After
   a quote or an item, the rest of the line is tried again.
3. What is left is text. If a paragraph is open in a container that the
   line did not continue, the text is a lazy line of that paragraph and
   nothing closes. Otherwise the containers that the line did not
   continue close, and the text goes to the last that it did.

Only the container on top of the stack can have a leaf block open: a
container's leaves are ended before a container opens inside it.

A tab can be read in part, as the column after a `>`, the indentation
of a list item or the indentation of a fence. It is not expanded: a
line of code or HTML then starts with the tab, at the tab's own column,
and `tree.Line.split_tab` says so.
"""

__all__ = ["parse"]

import abc

from markdowncheck.syntax import blocks, list_items, quotes, tree
from markdowncheck.syntax.cursor import TAB_STOP, Cursor


class _Frame(abc.ABC):
    """An open container: what the document and the others share.

    Attributes:
        line: The line of the container's first character.
        column: The column of the container's first character.
        children: The blocks inside it that are finished.
    """

    holds_items = False

    def __init__(self, line: int, column: int) -> None:
        self.line = line
        self.column = column
        self.children: list[tree.Node] = []

    def continued(
        self, cursor: Cursor, *, blank: bool, empty: bool
    ) -> Cursor | None:
        """Read what a line needs to stay inside the container.

        Args:
            cursor: The line, read as far as the container's parent.
            blank: True when only spaces and tabs are left of the line.
            empty: True when no block has started in the container.

        Returns:
            The line, read as far as the container's content, or None
            when the line does not continue the container.
        """
        del blank, empty
        return cursor

    @abc.abstractmethod
    def node(self) -> tree.Node:
        """Give the container as a node of the tree, once it is closed.

        Returns:
            The node, with the children the container has.
        """


class _Document(_Frame):
    """The document, the container at the bottom of the stack."""

    def node(self) -> tree.Document:
        return tree.Document(
            self.line, self.column, children=tuple(self.children)
        )


class _Quote(_Frame):
    """An open block quote, which every line continues with a `>`."""

    def continued(
        self, cursor: Cursor, *, blank: bool, empty: bool
    ) -> Cursor | None:
        del blank, empty
        return quotes.after_marker(cursor)

    def node(self) -> tree.Node:
        return tree.BlockQuote(
            self.line, self.column, children=tuple(self.children)
        )


class _List(_Frame):
    """An open list, which holds only items and every line continues.

    Attributes:
        line: The line of the marker of the first item.
        column: The column of that marker.
        children: The items that are closed.
        kind: The kind of the list's items, as `list_items.Opening` has
            it.
    """

    holds_items = True

    def __init__(self, line: int, item: list_items.Opening) -> None:
        super().__init__(line, item.at + 1)
        self.kind = item.kind
        self._start = item.start

    def node(self) -> tree.Node:
        bullet = self.kind if self._start is None else ""
        return tree.List(
            self.line,
            self.column,
            bullet,
            self._start,
            children=tuple(self.children),
        )


class _Item(_Frame):
    """An open list item, which a line continues by its indentation.

    A blank line continues it too, unless nothing has started in it: an
    item can begin with at most one blank line.
    """

    def __init__(self, line: int, item: list_items.Opening) -> None:
        super().__init__(line, item.at + 1)
        self._width = item.width

    def continued(
        self, cursor: Cursor, *, blank: bool, empty: bool
    ) -> Cursor | None:
        if blank and empty:
            return None
        inside = cursor.past(self._width)
        if inside.column - cursor.column == self._width:
            return inside
        if not blank:
            return None
        # A blank line shorter than the indentation: all of it is read.
        return inside.past(TAB_STOP * len(cursor.text))

    def node(self) -> tree.Node:
        return tree.ListItem(
            self.line, self.column, children=tuple(self.children)
        )


class _Builder:
    """The containers that are open, and the leaves of the top one.

    A container is named by its index in the stack. In the methods that
    read a line, `matched` is the index of the innermost container that
    the line has continued or opened so far, and `end` is the index in
    the line after its last character that is no space or tab.
    """

    def __init__(self) -> None:
        self._document = _Document(1, 1)
        self._stack: list[_Frame] = [self._document]
        self._leaves = blocks.Leaves()

    @property
    def _top(self) -> int:
        return len(self._stack) - 1

    def _end_leaves(self) -> None:
        self._stack[-1].children += self._leaves.close()
        self._leaves = blocks.Leaves()

    def _close_top(self) -> None:
        self._end_leaves()
        frame = self._stack.pop()
        self._stack[-1].children.append(frame.node())

    def _close_above(self, matched: int) -> None:
        while self._top > matched:
            self._close_top()

    def _settle(self, matched: int) -> None:
        """Close down to a container that can hold a block.

        Args:
            matched: The innermost container that the line continued. If
                it is a list, the list closes too, because a list holds
                nothing but items.
        """
        self._close_above(matched)
        if self._stack[-1].holds_items:
            self._close_top()

    def _open(self, frame: _Frame) -> None:
        self._end_leaves()
        self._stack.append(frame)

    def _continued(self, cursor: Cursor, end: int) -> tuple[int, Cursor]:
        for index in range(1, len(self._stack)):
            frame = self._stack[index]
            empty = (
                index == self._top
                and not frame.children
                and self._leaves.empty
            )
            inside = frame.continued(
                cursor, blank=cursor.offset >= end, empty=empty
            )
            if inside is None:
                return index - 1, cursor
            cursor = inside
        return self._top, cursor

    def _quote(self, matched: int, cursor: Cursor) -> Cursor | None:
        inside = quotes.after_marker(cursor)
        if inside is None:
            return None
        self._settle(matched)
        self._open(_Quote(cursor.line, cursor.indent()[1] + 1))
        return inside

    def _leaf(self, matched: int, cursor: Cursor) -> bool:
        """Start a leaf block, in the innermost container of the line.

        Args:
            matched: The innermost container that the line is in.
            cursor: The line, read as far as that container's content.

        Returns:
            True when a block started. Nothing has changed otherwise.
        """
        if matched == self._top and not self._stack[-1].holds_items:
            return self._leaves.starts(cursor)
        # The open leaves are of a container that the line has left, so
        # they close only if the line does start a block.
        fresh = blocks.Leaves()
        if not fresh.starts(cursor, maybe_lazy=self._leaves.in_paragraph):
            return False
        self._settle(matched)
        self._leaves = fresh
        return True

    def _item(self, matched: int, cursor: Cursor) -> Cursor | None:
        in_paragraph = matched == self._top and self._leaves.in_paragraph
        item = list_items.opening(cursor, in_paragraph=in_paragraph)
        if item is None:
            return None
        self._close_above(matched)
        top = self._stack[-1]
        if isinstance(top, _List) and top.kind != item.kind:
            self._close_top()
        if not self._stack[-1].holds_items:
            self._open(_List(cursor.line, item))
        self._open(_Item(cursor.line, item))
        return item.content

    def _text(self, matched: int, cursor: Cursor, end: int) -> None:
        if cursor.offset >= end:
            self._close_above(matched)
        elif matched == self._top or not self._leaves.in_paragraph:
            self._settle(matched)
        self._leaves.text(cursor)

    def _starts(self, matched: int, cursor: Cursor, end: int) -> None:
        while cursor.offset < end:
            inside = self._quote(matched, cursor)
            if inside is None:
                if self._leaf(matched, cursor):
                    return
                inside = self._item(matched, cursor)
            if inside is None:
                break
            matched, cursor = self._top, inside
        self._text(matched, cursor, end)

    def feed(self, cursor: Cursor) -> None:
        end = len(cursor.text.rstrip(" \t"))
        matched, cursor = self._continued(cursor, end)
        if matched == self._top and self._leaves.continues(cursor):
            return
        self._starts(matched, cursor, end)

    def close(self) -> tree.Document:
        self._close_above(0)
        self._end_leaves()
        return self._document.node()


def parse(text: str) -> tree.Document:
    """Read the block structure of a document.

    Args:
        text: The decoded text of a file, as `decode` gives it.

    Returns:
        The document, whose children are its blocks. Headings and
        paragraphs hold their lines, and their inlines are not read yet.
    """
    builder = _Builder()
    for number, line in enumerate(blocks.lines_of(text), start=1):
        builder.feed(Cursor(number, line))
    return builder.close()
