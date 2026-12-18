# python-kind: library
"""The DIALECT rules: the constructs outside the narrowed dialect.

The first four ban a kind of node that the parser finds by CommonMark's
own conditions. CommonMark has no tables, so DIALECT-005 reads the lines
of each paragraph for a header row followed by a delimiter row.
"""

__all__ = [
    "Dialect001",
    "Dialect002",
    "Dialect003",
    "Dialect004",
    "Dialect005",
    "RULES",
]

import itertools
from typing import override

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.standard import (
    DELIMITER_ALIGNMENT,
    DELIMITER_DASH,
    DELIMITER_PADDING,
    DELIMITER_SEPARATOR,
    FENCE_CHARACTER,
)
from markdowncheck.syntax import tree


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


class Dialect003(base.NodeRule):
    """MKD-DIALECT-003: no HTML block and no inline HTML."""

    rule_id = "MKD-DIALECT-003"
    node_types = (tree.HtmlBlock, tree.HtmlInline)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        block = isinstance(node, tree.HtmlBlock)
        return base.report([node], "an HTML block" if block else "inline HTML")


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


def _separators(text: str) -> list[int]:
    """Give the index of each `|` that no backslash escapes.

    A `|` directly after a backslash is escaped, whatever comes before
    that backslash, and wherever it stands, a code span included.

    Args:
        text: One line of a paragraph.

    Returns:
        The indexes, in order.
    """
    return [
        index
        for index, char in enumerate(text)
        if char == DELIMITER_SEPARATOR
        and not text.endswith("\\", 0, index)
    ]


def _header_cells(text: str) -> int:
    """Count the cells of the line before a delimiter row.

    Args:
        text: A line of a paragraph, which starts at its first character
            that is not indentation.

    Returns:
        The number of cells. A separator at the start or end of the line
        does not begin one.
    """
    last = len(text.rstrip(DELIMITER_PADDING)) - 1
    inner = [index for index in _separators(text) if index not in {0, last}]
    return 1 + len(inner)


def _is_delimiter_cell(cell: str) -> bool:
    mark = DELIMITER_ALIGNMENT
    dashes = cell.strip(DELIMITER_PADDING)
    dashes = dashes.removeprefix(mark).removesuffix(mark)
    return bool(dashes) and not dashes.strip(DELIMITER_DASH)


def _delimiter_cells(text: str) -> int:
    """Count the cells of a line, if the line is a delimiter row.

    Args:
        text: One line of a paragraph.

    Returns:
        The number of cells of a delimiter row, or 0 for a line that is
        none.
    """
    separator = DELIMITER_SEPARATOR
    if separator not in text:
        return 0
    row = text.strip(DELIMITER_PADDING)
    inner = row.removeprefix(separator).removesuffix(separator)
    cells = inner.split(separator)
    return len(cells) if all(map(_is_delimiter_cell, cells)) else 0


def _header_row(paragraph: tree.Node) -> tree.Line | None:
    """Find the header row of the table in a paragraph.

    A table takes the rest of its paragraph as its rows, so a paragraph
    holds at most one.

    Args:
        paragraph: The paragraph to read.

    Returns:
        The first line that a delimiter row of as many cells follows, or
        None when there is none.
    """
    for header, row in itertools.pairwise(paragraph.lines):
        cells = _delimiter_cells(row.text)
        if cells and cells == _header_cells(header.text):
            return header
    return None


class Dialect005(base.NodeRule):
    """MKD-DIALECT-005: no table in GitHub Flavored Markdown form."""

    rule_id = "MKD-DIALECT-005"
    node_types = (tree.Paragraph,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        header = _header_row(node)
        if header is None:
            return base.Outcome(True)
        finding = base.Finding(header.line, header.column, "a table")
        return base.Outcome(True, (finding,))


RULES: tuple[type[base.Rule], ...] = (
    Dialect001,
    Dialect002,
    Dialect003,
    Dialect004,
    Dialect005,
)
