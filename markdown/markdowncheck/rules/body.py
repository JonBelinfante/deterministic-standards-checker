# python-kind: library
"""The BODY rules: code languages, bullets, images and bare URLs."""

__all__ = [
    "Body001",
    "Body002",
    "Body003",
    "Body004",
    "RULES",
]

from collections.abc import Iterator
from typing import override

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.standard import BULLET_MARKER, URL_SCHEMES
from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import tree

# What alternative text may hold and still be blank. A line ending is
# the `\n` between two lines of content; a lone CR is an ordinary
# character (Markdown decision 008).
_BLANK = frozenset(" \t\n")


class Body001(base.NodeRule):
    """MKD-BODY-001: every fenced code block names its language."""

    rule_id = "MKD-BODY-001"
    node_types = (tree.CodeBlock,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.form != tree.FENCED:
            return base.Outcome()
        # The info string has no spaces or tabs around it, so it has a
        # first word exactly when it is not empty.
        unnamed = [] if node.info else [node]
        return base.report(
            unnamed, "the fenced code block does not name its language"
        )


class Body002(base.NodeRule):
    """MKD-BODY-002: every bullet list uses `-` as its marker."""

    rule_id = "MKD-BODY-002"
    node_types = (tree.List,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not node.bullet:
            return base.Outcome()
        other = [node] if node.bullet != BULLET_MARKER else []
        return base.report(other, "the bullet list is not marked with `-`")


def _is_blank(image: tree.Image) -> bool:
    # Read in place: images nest as deep as their file, and a copy of
    # each alternative text would cost the square of that depth.
    span = slice(image.start, image.end).indices(len(image.source))
    return all(image.source[at] in _BLANK for at in range(*span))


class Body003(base.NodeRule):
    """MKD-BODY-003: every image has alternative text."""

    rule_id = "MKD-BODY-003"
    node_types = (tree.Image,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        blank = [node] if _is_blank(node) else []
        return base.report(blank, "the image has no alternative text")


def _starts(text: str, wanted: str) -> Iterator[int]:
    at = text.find(wanted)
    while at >= 0:
        yield at
        at = text.find(wanted, at + len(wanted))


def _url_findings(text: tree.Text) -> list[base.Finding]:
    folded = chars.fold(text.text)
    places: list[int] = []
    for scheme in URL_SCHEMES:
        places += _starts(folded, scheme)
    return [
        base.Finding(
            text.line,
            text.column + at,
            "a bare URL stands outside a link, an autolink and a code span",
        )
        for at in sorted(places)
    ]


class Body004(base.NodeRule):
    """MKD-BODY-004: no bare URL in text.

    Text outside links and images is exactly the text nodes that are
    children of a paragraph or a heading: emphasis makes no node, and
    the text of a link or an image is inside that node.
    """

    rule_id = "MKD-BODY-004"
    node_types = (tree.Paragraph, tree.Heading)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        texts = [
            child for child in node.children if isinstance(child, tree.Text)
        ]
        found: list[base.Finding] = []
        for text in texts:
            found += _url_findings(text)
        return base.Outcome(bool(texts), tuple(found))


RULES: tuple[type[base.Rule], ...] = (
    Body001,
    Body002,
    Body003,
    Body004,
)
