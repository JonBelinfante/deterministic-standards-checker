# python-kind: library
"""The DIALECT rules: the constructs outside the narrowed dialect.

Each bans a kind of node that the parser finds by CommonMark's own
conditions. There is no rule about tables: CommonMark has none, so a
table is read as a paragraph (Markdown decision 013).
"""

__all__ = [
    "Dialect001",
    "Dialect002",
    "Dialect003",
    "Dialect004",
    "RULES",
]

from typing import override

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.standard import FENCE_CHARACTER
from markdowncheck.syntax import tree


BLOCK = "an HTML block"
TOC_MARKERS = ("<!-- toc -->", "<!-- tocstop -->")
FRONT_MATTER_FENCE = "---"
FRONT_MATTER_FIRST_LINE = 2


def _setext_detail(node: tree.Node, source: Source) -> str:
    opens = source.lines[:1] == (FRONT_MATTER_FENCE,)
    if opens and node.line == FRONT_MATTER_FIRST_LINE:
        return (
            "front matter between two `---` lines, read as a setext heading"
        )
    return "a setext heading"


class Dialect001(base.NodeRule):
    """MKD-DIALECT-001: every heading is an ATX heading."""

    rule_id = "MKD-DIALECT-001"
    node_types = (tree.Heading,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.form != tree.SETEXT:
            return base.report([], "")
        return base.report([node], _setext_detail(node, source))


def _code_block_fault(block: tree.CodeBlock) -> str:
    if block.form == tree.INDENTED:
        return "an indented code block"
    if block.fence != FENCE_CHARACTER:
        return "a code block fenced with tildes"
    return ""


class Dialect002(base.NodeRule):
    """MKD-DIALECT-002: every code block is fenced with backticks."""

    rule_id = "MKD-DIALECT-002"
    node_types = (tree.CodeBlock,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        fault = _code_block_fault(node)
        return base.report([node] if fault else [], fault)


def _is_toc_marker(node: tree.HtmlBlock) -> bool:
    """Say whether a block is one of the two table-of-contents markers.

    Args:
        node: The HTML block.

    Returns:
        True when the block is one line that holds exactly a marker, at
        the first column of the file.
    """
    only = len(node.lines) == 1
    return only and node.column == 1 and node.lines[0].text in TOC_MARKERS


class Dialect003(base.NodeRule):
    """MKD-DIALECT-003: no HTML block and no inline HTML.

    The two table-of-contents markers, each alone on a line at the
    first column, are the one exception (Markdown decision 014).
    """

    rule_id = "MKD-DIALECT-003"
    node_types = (tree.HtmlBlock, tree.HtmlInline)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(node, tree.HtmlBlock):
            return base.report([] if _is_toc_marker(node) else [node], BLOCK)
        return base.report([node], "inline HTML")


class Dialect004(base.NodeRule):
    """MKD-DIALECT-004: no link reference definition.

    A reference link or image exists only through a definition, so the
    definition alone is reported.
    """

    rule_id = "MKD-DIALECT-004"
    node_types = (tree.LinkDefinition,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return base.report([node], "a link reference definition")


RULES: tuple[type[base.Rule], ...] = (
    Dialect001,
    Dialect002,
    Dialect003,
    Dialect004,
)
