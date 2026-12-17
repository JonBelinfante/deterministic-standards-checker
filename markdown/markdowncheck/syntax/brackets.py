# python-kind: library
"""Links and images, from the brackets of their text.

A `[` or a `![` is an opener, and waits on a stack until a `]` is read
(Markdown decision 010). The `]` belongs to the newest opener. Together
they are a link or an image when an inline destination follows, or when
a label follows or is made by the text that the link reference
definitions of the document know.

A link holds no other link, so a link that is made puts every `[` that
is still waiting out of use. A `![` stays in use, because an image may
hold a link.
"""

__all__ = ["Brackets"]

from dataclasses import dataclass

from markdowncheck.syntax import labels, link_targets, tree
from markdowncheck.syntax.content import Content, Found


@dataclass(frozen=True)
class _Opener:
    """A `[` or a `![` that no `]` has been read for.

    Attributes:
        start: The index of its first character, the `!` of an image.
        text: The index after its `[`, where the link text starts.
        image: True for a `![`.
        first: How many inlines had been found when it was read. Those
            found after them are inside it.
        order: How many openers had been read, this one included.
    """

    start: int
    text: int
    image: bool
    first: int
    order: int


class Brackets:
    """The openers of one paragraph or heading, and what closes them."""

    def __init__(self, content: Content, defined: frozenset[str]) -> None:
        """Start with no openers.

        Args:
            content: The content of the paragraph or heading.
            defined: The labels of the document's link reference
                definitions, each as `labels.key` gives it.
        """
        self._content = content
        self._defined = defined
        self._stack: list[_Opener] = []
        self._read = 0
        # A `[` below this height in the stack is out of use.
        self._floor = 0

    def push(self, start: int, *, image: bool, first: int) -> int:
        """Put an opener on the stack.

        Args:
            start: The index of the `[`, or of the `!` of an image.
            image: True for a `![`.
            first: How many inlines have been found so far.

        Returns:
            The index after the opener.
        """
        text = start + len("![" if image else "[")
        self._read += 1
        self._stack.append(_Opener(start, text, image, first, self._read))
        return text

    def _take(self) -> _Opener | None:
        """Take the newest opener off the stack.

        Returns:
            The opener, or None when there is none or it is out of use.
        """
        if not self._stack:
            return None
        opener = self._stack.pop()
        height = len(self._stack)
        usable = opener.image or height >= self._floor
        self._floor = min(self._floor, height)
        return opener if usable else None

    def _known(self, start: int, end: int) -> bool:
        return labels.key(self._content.text, start, end) in self._defined

    def _reference_end(self, opener: _Opener, at: int) -> int | None:
        """Find the end of a reference link or image.

        A label that follows the text decides alone, whether the
        document defines it or not. With no label after it, or with
        `[]`, the text itself is the label, unless it holds brackets.

        Args:
            opener: The opener of the text.
            at: The index of the `]` of the text.

        Returns:
            The index after the link or image, or None when it is none.
        """
        text, end = self._content.text, at + 1
        close = labels.closing(text, end)
        if close is not None:
            if labels.key(text, end + 1, close) is not None:
                return close + 1 if self._known(end + 1, close) else None
            if close == end + 1:
                end = close + 1
        if opener.order != self._read or not self._known(opener.text, at):
            return None
        return end

    def _end(self, opener: _Opener, at: int) -> tuple[int, str] | None:
        end = link_targets.inline_end(self._content.text, at + 1)
        if end is not None:
            return end, tree.INLINE
        end = self._reference_end(opener, at)
        return None if end is None else (end, tree.REFERENCE)

    def _node(
        self, opener: _Opener, at: int, form: str, inside: list[Found]
    ) -> tree.Node:
        place = self._content.place(opener.start)
        children = self._content.nodes(inside, opener.text, at)
        if opener.image:
            return tree.Image(
                *place,
                form,
                self._content.text,
                start=opener.text,
                end=at,
                children=children,
            )
        return tree.Link(*place, form, children=children)

    def close(self, at: int, found: list[Found]) -> int:
        """Read a `]`, and make a link or an image if it closes one.

        Args:
            at: The index of the `]`.
            found: The inlines found so far. When a link or an image is
                made, those inside it are replaced by it.

        Returns:
            The index at which reading goes on: after the link or image,
            or after the `]` when the `]` is text.
        """
        opener = self._take()
        if opener is None:
            return at + 1
        closed = self._end(opener, at)
        if closed is None:
            return at + 1
        end, form = closed
        node = self._node(opener, at, form, found[opener.first :])
        del found[opener.first :]
        found.append(Found(opener.start, end, node))
        if not opener.image:
            self._floor = len(self._stack)
        return end
