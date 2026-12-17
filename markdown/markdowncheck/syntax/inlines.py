# python-kind: library
"""The inlines of a paragraph or a heading (Markdown decision 001).

The content is read once, from left to right. Each character that can
start or end an inline has its own step:

1. A backslash escapes an ASCII punctuation character, which then
   starts nothing. Both stay in the text, as written.
2. A backtick run is a code span if a run of its length closes it.
3. A `<` starts an autolink, or else one element of raw HTML.
4. A `[` or a `![` waits on a stack, and a `]` makes a link or an image
   of it, or is text.

So a code span, an autolink or raw HTML that starts in the text of a
link takes any `]` inside it. Everything that no step takes is text.
Emphasis is not read, and entities stay as written.
"""

__all__ = ["labels_of", "parse"]

from collections.abc import Iterator, Sequence
import re

from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import (
    autolinks,
    brackets,
    code_spans,
    labels,
    raw_html,
    tree,
)
from markdowncheck.syntax.content import Content, Found

_SPECIAL = re.compile(r"[\\`<!\[\]]", re.ASCII)


class _Reader:
    """The reading of one paragraph or heading."""

    def __init__(self, content: Content, defined: frozenset[str]) -> None:
        self._content = content
        self._text = content.text
        self._code = code_spans.CodeSpans(content.text)
        self._html = raw_html.RawHtml(content.text)
        self._brackets = brackets.Brackets(content, defined)
        self._found: list[Found] = []
        self._steps = {
            "\\": self._escape,
            "`": self._code_span,
            "<": self._angle,
            "!": self._bang,
            "[": self._open,
            "]": self._close,
        }

    def _take(self, kind: type[tree.Node], start: int, end: int) -> int:
        node = kind(*self._content.place(start), self._text[start:end])
        self._found.append(Found(start, end, node))
        return end

    def _escape(self, at: int) -> int:
        escaped = self._text[at + 1 : at + 2] in chars.PUNCTUATION
        return at + 2 if escaped else at + 1

    def _code_span(self, at: int) -> int:
        end, closed = self._code.read(at)
        return self._take(tree.CodeSpan, at, end) if closed else end

    def _angle(self, at: int) -> int:
        end = autolinks.end(self._text, at)
        if end is not None:
            return self._take(tree.Autolink, at, end)
        end = self._html.end(at)
        if end is not None:
            return self._take(tree.HtmlInline, at, end)
        return at + 1

    def _bang(self, at: int) -> int:
        if not self._text.startswith("[", at + 1):
            return at + 1
        return self._brackets.push(at, image=True, first=len(self._found))

    def _open(self, at: int) -> int:
        return self._brackets.push(at, image=False, first=len(self._found))

    def _close(self, at: int) -> int:
        return self._brackets.close(at, self._found)

    def read(self) -> tuple[tree.Node, ...]:
        at = 0
        while special := _SPECIAL.search(self._text, at):
            at = self._steps[special[0]](special.start())
        return self._content.nodes(self._found, 0, len(self._text))


def _definitions(document: tree.Document) -> Iterator[tree.LinkDefinition]:
    # A tree can be as deep as its file, so the walk does not recurse.
    waiting: list[tree.Node] = [document]
    while waiting:
        node = waiting.pop()
        if isinstance(node, tree.LinkDefinition):
            yield node
        waiting += node.children


def labels_of(document: tree.Document) -> frozenset[str]:
    """Give the labels that the reference links of a document can use.

    A definition counts wherever it stands: before or after the link,
    and inside a block quote or a list item.

    Args:
        document: The block structure of a file.

    Returns:
        The labels of its link reference definitions, as they are
        matched (Markdown decision 009).
    """
    keys = (
        labels.key(node.label, 0, len(node.label))
        for node in _definitions(document)
    )
    return frozenset(key for key in keys if key is not None)


def parse(
    lines: Sequence[tree.Line], defined: frozenset[str]
) -> tuple[tree.Node, ...]:
    """Read the inlines of a paragraph or a heading.

    Args:
        lines: The lines of the block's content, as `tree.Paragraph` and
            `tree.Heading` hold them. A heading with no text has none.
        defined: The labels of the whole document, from `labels_of`.

    Returns:
        The children of the block, in document order.
    """
    return _Reader(Content(lines), defined).read()
