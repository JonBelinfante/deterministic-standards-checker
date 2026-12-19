# python-kind: library
"""The content of one paragraph or heading, as one string.

The lines of the block are joined with `\\n`, so an inline can cross
from one line to the next. An index in that string maps back to the
line and column of the file through the column that each line starts at
(Markdown decision 001), and every character between the inlines that
were found is text.
"""

__all__ = ["Content", "Found"]

import bisect
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from markdowncheck.syntax import tree


@dataclass(frozen=True)
class Found:
    """An inline that is not text, and the part of the content it fills.

    Attributes:
        start: The index of its first character.
        end: The index after its last character.
        node: The inline as a node of the tree.
    """

    start: int
    end: int
    node: tree.Node


class Content:
    """The joined lines of a block, and where each character stands.

    Attributes:
        text: The text of the lines, joined with `\\n`.
    """

    def __init__(self, lines: Sequence[tree.Line]) -> None:
        """Join the lines of a block.

        Args:
            lines: The lines of a paragraph or a heading, in order.
        """
        self.text = "\n".join(line.text for line in lines)
        self._lines = tuple(lines)
        self._starts: list[int] = []
        start = 0
        for line in lines:
            self._starts.append(start)
            start += len(line.text) + 1

    def place(self, at: int) -> tuple[int, int]:
        """Give the place in the file of one character of the text.

        Args:
            at: The index of the character in `text`.

        Returns:
            The line and the column, both counted from 1.
        """
        index = bisect.bisect_right(self._starts, at) - 1
        line = self._lines[index]
        return line.line, line.column + at - self._starts[index]

    def _texts(self, start: int, end: int) -> Iterator[tree.Text]:
        for piece in self.text[start:end].split("\n"):
            if piece:
                yield tree.Text(*self.place(start), piece)
            start += len(piece) + 1

    def nodes(
        self, found: Sequence[Found], start: int, end: int
    ) -> tuple[tree.Node, ...]:
        """Give the inlines of a part of the text, with its text nodes.

        Args:
            found: The inlines in that part that are not text, in order,
                none inside another.
            start: The index at which the part starts.
            end: The index after the part.

        Returns:
            The inlines, and between them the text, cut at each line
            ending.
        """
        nodes: list[tree.Node] = []
        for inline in found:
            nodes += self._texts(start, inline.start)
            nodes.append(inline.node)
            start = inline.end
        nodes += self._texts(start, end)
        return tuple(nodes)
