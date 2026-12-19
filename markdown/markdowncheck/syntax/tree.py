# python-kind: library
"""The nodes of a parsed Markdown document (design 4.10).

Every node is a frozen data class with the line and column of its first
character, both counted from 1, as C3 and C4 of the standard define it.
A column counts the code points of the decoded line, and a tab is one
(C2). Every node has `children`, a tuple that is empty for a node that
holds no other node.

A tree can be as deep as its file is long (Markdown decision 010), so
nodes are compared without recursion and their `repr` leaves the
children out.
"""

from __future__ import annotations

__all__ = [
    "ATX",
    "FENCED",
    "INDENTED",
    "INLINE",
    "REFERENCE",
    "SETEXT",
    "Autolink",
    "BlockQuote",
    "CodeBlock",
    "CodeSpan",
    "Document",
    "Heading",
    "HtmlBlock",
    "HtmlInline",
    "Image",
    "Line",
    "Link",
    "LinkDefinition",
    "List",
    "ListItem",
    "Node",
    "Paragraph",
    "Text",
    "ThematicBreak",
]

from dataclasses import dataclass, field

ATX = "atx"
SETEXT = "setext"
FENCED = "fenced"
INDENTED = "indented"
INLINE = "inline"
REFERENCE = "reference"


@dataclass(frozen=True)
class Line:
    """One line of a block's content, without container markers.

    It is not a node: it is what a block holds of one line of the file.

    Attributes:
        line: The line of the file.
        column: The column of the file at which `text` starts.
        text: The characters of the line from `column`, as written, with
            no tab expanded and no line ending.
        split_tab: True when `text` starts with a tab of which only the
            later columns belong to the content: the columns before them
            were read as the indentation of a container or of the block.
    """

    line: int
    column: int
    text: str
    split_tab: bool = False


@dataclass(frozen=True, eq=False, repr=False)
class Node:
    """What every block and every inline has.

    Two nodes are equal when they are of one kind, have equal fields and
    have equal children in the same order. A subclass is declared with
    `eq=False` and `repr=False`, because the methods that a data class
    generates recurse over the children.

    Attributes:
        line: The line of the node's first character.
        column: The column of the node's first character.
        children: The nodes inside this one, in document order.
    """

    line: int
    column: int
    children: tuple[Node, ...] = field(default=(), kw_only=True)

    def __eq__(self, other: object) -> bool:
        """Compare two trees without recursion.

        Args:
            other: What to compare with.

        Returns:
            True when both are the same tree.
        """
        if not isinstance(other, Node):
            return NotImplemented
        waiting = [(self, other)]
        while waiting:
            left, right = waiting.pop()
            if not left._same_node(right):
                return False
            waiting += zip(left.children, right.children, strict=True)
        return True

    def _own(self) -> dict[str, object]:
        # The children stand aside, so that no comparison descends.
        return self.__dict__ | {"children": ()}

    def _same_node(self, other: Node) -> bool:
        if type(self) is not type(other):
            return False
        if len(self.children) != len(other.children):
            return False
        return self._own() == other._own()

    def __hash__(self) -> int:
        """Hash the node by its position, which equal nodes share.

        Returns:
            The hash of the line and the column.
        """
        return hash((self.line, self.column))

    def __repr__(self) -> str:
        """Name the node and its position, without its fields.

        Returns:
            The kind of node, its line and its column.
        """
        name = type(self).__name__
        return f"{name}(line={self.line}, column={self.column})"


@dataclass(frozen=True, eq=False, repr=False)
class Document(Node):
    """The whole file, whose children are its top-level blocks.

    A document is at line 1, column 1.
    """


@dataclass(frozen=True, eq=False, repr=False)
class Heading(Node):
    """An ATX or a setext heading, whose children are its inlines.

    It is at the first `#` of an ATX heading, and at the first character
    of a setext heading's first line of text.

    Attributes:
        level: The level, 1 to 6.
        form: `ATX` or `SETEXT`.
        text: The heading text as written, as the standard defines it.
        lines: The lines of the heading's content, without the ATX
            markers or the setext underline.
    """

    level: int
    form: str
    text: str
    lines: tuple[Line, ...] = ()


@dataclass(frozen=True, eq=False, repr=False)
class ThematicBreak(Node):
    """A thematic break, at its first `*`, `-` or `_`."""


@dataclass(frozen=True, eq=False, repr=False)
class CodeBlock(Node):
    """A fenced or an indented code block.

    It is at the first backtick or tilde of a fence, and at the first
    character of an indented block's first line, after its indentation.

    Attributes:
        form: `FENCED` or `INDENTED`.
        fence: The fence character, a backtick or a tilde. Empty for an
            indented block.
        info: The info string as written, without the spaces and tabs
            around it. Empty for an indented block.
        lines: The lines of the block's content, without any fence, each
            with the column it starts at.
    """

    form: str
    fence: str = ""
    info: str = ""
    lines: tuple[Line, ...] = ()


@dataclass(frozen=True, eq=False, repr=False)
class HtmlBlock(Node):
    """An HTML block, at its `<`.

    Attributes:
        lines: The lines of the block.
    """

    lines: tuple[Line, ...] = ()


@dataclass(frozen=True, eq=False, repr=False)
class LinkDefinition(Node):
    """A link reference definition, at its `[`.

    Attributes:
        label: The label as written, between `[` and `]`, not folded.
    """

    label: str


@dataclass(frozen=True, eq=False, repr=False)
class Paragraph(Node):
    """A paragraph, whose children are its inlines.

    Attributes:
        lines: The lines of the paragraph, each with the column it
            starts at. An inline position maps back to the file through
            them.
    """

    lines: tuple[Line, ...] = ()


@dataclass(frozen=True, eq=False, repr=False)
class BlockQuote(Node):
    """A block quote, at its `>`, whose children are blocks."""


@dataclass(frozen=True, eq=False, repr=False)
class List(Node):
    """A list of items, at the marker of its first item.

    Attributes:
        bullet: The bullet character, `-`, `+` or `*`. Empty for an
            ordered list.
        start: The number of an ordered list's first item. None for a
            bullet list.
    """

    bullet: str
    start: int | None = None


@dataclass(frozen=True, eq=False, repr=False)
class ListItem(Node):
    """A list item, at its marker, whose children are blocks."""


@dataclass(frozen=True, eq=False, repr=False)
class Text(Node):
    """Literal text on one line, as written.

    It does not cross a line ending, so the character at index `i` of
    `text` is at column `column + i`. Backslashes, entities and emphasis
    markers stay in it.

    Attributes:
        text: The characters as written.
    """

    text: str


@dataclass(frozen=True, eq=False, repr=False)
class CodeSpan(Node):
    """A code span, at its first backtick.

    Attributes:
        text: The span as written, its backticks included, with `\\n`
            between the content of one line and the next.
    """

    text: str


@dataclass(frozen=True, eq=False, repr=False)
class Autolink(Node):
    """An autolink, at its `<`.

    Attributes:
        text: The autolink as written, `<` and `>` included.
    """

    text: str


@dataclass(frozen=True, eq=False, repr=False)
class HtmlInline(Node):
    """One inline HTML element, such as a tag or a comment, at its `<`.

    Attributes:
        text: The element as written, with `\\n` between the content of
            one line and the next.
    """

    text: str


@dataclass(frozen=True, eq=False, repr=False)
class Link(Node):
    """A link, at its `[`, whose children are the inlines of its text.

    Attributes:
        form: `INLINE` or `REFERENCE`.
    """

    form: str


@dataclass(frozen=True, eq=False, repr=False)
class Image(Node):
    """An image, at its `!`.

    Its children are the inlines of its description, so that raw HTML or
    another image inside the description is still found.

    The alternative text is read as `alt`. It is not stored: an image
    can hold another image as deep as its file is long, and a copy for
    each would take memory with the square of that depth (Markdown
    decision 010). Every image of a paragraph or heading shares the one
    string of its content.

    Attributes:
        form: `INLINE` or `REFERENCE`.
        source: The string that the alternative text is a part of.
        start: The index in `source` at which it starts.
        end: The index in `source` after it, or None for the end.
    """

    form: str
    source: str
    start: int = field(default=0, kw_only=True)
    end: int | None = field(default=None, kw_only=True)

    @property
    def alt(self) -> str:
        """Give the alternative text as written.

        Returns:
            The characters between `![` and `]`, with `\\n` between the
            content of one line and the next.
        """
        return self.source[self.start : self.end]

    def _own(self) -> dict[str, object]:
        # Two images are alike by their alternative text, whatever
        # stands around it.
        written = {"source": self.alt, "start": 0, "end": None}
        return super()._own() | written
