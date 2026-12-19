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
RULE_MARKERS = ("<!-- rules:begin ", "<!-- rules:end ")
MARKER_CLOSE = " -->"
NAME_LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ-")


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
        faults = [node] if node.form == tree.SETEXT else []
        return base.report(faults, "a setext heading")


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


def _is_rules_marker(text: str) -> bool:
    for start in RULE_MARKERS:
        name = text[len(start) : -len(MARKER_CLOSE)]
        shaped = text.startswith(start) and text.endswith(MARKER_CLOSE)
        if shaped and name and set(name) <= NAME_LETTERS:
            return True
    return False


def _is_marker(node: tree.HtmlBlock) -> bool:
    """Say whether a block is a marker that the standard allows.

    The markers are the two of a table of contents and the two of a
    generated table of rules, which name a family in capital letters.

    Args:
        node: The HTML block.

    Returns:
        True when the block is one line that holds exactly a marker, at
        the first column of the file.
    """
    if len(node.lines) != 1 or node.column != 1:
        return False
    text = node.lines[0].text
    return text in TOC_MARKERS or _is_rules_marker(text)


class Dialect003(base.NodeRule):
    """MKD-DIALECT-003: no HTML block and no inline HTML.

    The two table-of-contents markers and the two markers of a generated
    table of rules, each alone on a line at the first column, are the
    exception (Markdown decisions 014 and 016).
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
            return base.report([] if _is_marker(node) else [node], BLOCK)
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
