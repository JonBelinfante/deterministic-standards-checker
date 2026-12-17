# python-kind: library
"""The headings of a document and their parents (design 4.6).

A heading is ATX or setext, wherever it is, block quotes and list items
included. Its parent is the nearest heading before it whose level is
lower. This is the one place that computes them, so the rules that ask
cannot disagree.
"""

from __future__ import annotations

__all__ = ["Entry", "outline"]

from dataclasses import dataclass

from markdowncheck.syntax import tree


@dataclass(frozen=True)
class Entry:
    """One heading of the outline.

    Attributes:
        heading: The heading's node in the tree, which holds its level,
            its heading text as written and its position.
        parent: The index in the outline of the parent heading. None
            when no heading before this one has a lower level.
    """

    heading: tree.Heading
    parent: int | None


def _headings(document: tree.Document) -> list[tree.Heading]:
    # A tree can be as deep as its file, so the walk does not recurse.
    found = []
    waiting: list[tree.Node] = [document]
    while waiting:
        node = waiting.pop()
        if isinstance(node, tree.Heading):
            found.append(node)
        else:
            waiting += reversed(node.children)
    return found


def outline(document: tree.Document) -> tuple[Entry, ...]:
    """Give the headings of a document in order, each with its parent.

    Args:
        document: The parsed document.

    Returns:
        One entry for each heading, in document order.
    """
    entries: list[Entry] = []
    # The indexes of the headings that can still be a parent, whose
    # levels rise strictly from the first to the last.
    open_indexes: list[int] = []
    for heading in _headings(document):
        while (
            open_indexes
            and entries[open_indexes[-1]].heading.level >= heading.level
        ):
            open_indexes.pop()
        parent = open_indexes[-1] if open_indexes else None
        open_indexes.append(len(entries))
        entries.append(Entry(heading, parent))
    return tuple(entries)
