# python-kind: library
"""The projection of the parser's tree (Markdown decision 007)."""

__all__ = ["project"]

from collections.abc import Iterator, Sequence

from markdowncheck.syntax import tree
from tools import oracle_blocks as blocks

# The blocks of the parser's tree, by the name cmark's XML gives each.
_KINDS: dict[type[tree.Node], str] = {
    tree.Heading: blocks.HEADING,
    tree.ThematicBreak: "thematic_break",
    tree.CodeBlock: blocks.CODE_BLOCK,
    tree.HtmlBlock: "html_block",
    tree.Paragraph: blocks.PARAGRAPH,
    tree.BlockQuote: "block_quote",
    tree.List: blocks.LIST,
    tree.ListItem: "item",
}
_LEAF_INLINES: dict[type[tree.Node], str] = {
    tree.CodeSpan: blocks.CODE,
    tree.Autolink: blocks.AUTOLINK,
    tree.HtmlInline: blocks.HTML,
}
_HOLDERS: dict[type[tree.Node], str] = {
    tree.Link: blocks.LINK,
    tree.Image: blocks.IMAGE,
}


def _inline_items(node: tree.Node) -> Iterator[tuple[str, str]]:
    # A tree can be as deep as its file, so the walk does not recurse.
    waiting: list[tree.Node | str] = list(reversed(node.children))
    while waiting:
        child = waiting.pop()
        if isinstance(child, str):
            yield child, ""
        elif isinstance(child, tree.Text):
            yield blocks.TEXT, child.text
        elif holder := _HOLDERS.get(type(child)):
            yield holder, ""
            waiting.append(blocks.CLOSED + holder)
            waiting += reversed(child.children)
        else:
            yield _LEAF_INLINES[type(child)], ""


def _after_blank(lines: Sequence[str], node: tree.Node) -> bool:
    before = lines[node.line - 2] if node.line > 1 else ""
    return not before.strip(" \t>")


def _takes_definitions(node: tree.Node) -> bool:
    if isinstance(node, tree.Heading):
        return node.form == tree.SETEXT
    return isinstance(node, tree.Paragraph | tree.LinkDefinition)


def _starts(
    siblings: Sequence[tree.Node], lines: Sequence[str]
) -> Iterator[tuple[tree.Node, blocks.Place]]:
    """Give the blocks of one container, each where cmark starts it.

    Args:
        siblings: The children of the container, in order.
        lines: The lines of the source.

    Yields:
        Each block that is no link reference definition, and its place:
        its own, or that of the first definition of its paragraph.
    """
    first: blocks.Place | None = None
    for node in siblings:
        if not _takes_definitions(node):
            first = None
        elif first is None or _after_blank(lines, node):
            first = node.line, node.column
        if not isinstance(node, tree.LinkDefinition):
            yield node, first or (node.line, node.column)
            first = None


def _detail(node: tree.Node) -> str:
    if isinstance(node, tree.Heading):
        return blocks.heading(node.level, node.form)
    if isinstance(node, tree.List) and node.start is None:
        return blocks.bullet(node.bullet)
    if isinstance(node, tree.List):
        return blocks.ordered(node.start)
    return ""


def _block(
    node: tree.Node, depth: int, place: blocks.Place, lines: Sequence[str]
) -> blocks.Block:
    kind = _KINDS[type(node)]
    inlines: tuple[str, ...] = ()
    if kind in blocks.WITH_INLINES:
        inlines = blocks.joined(_inline_items(node))
    marker = blocks.character(lines, place)
    return blocks.Block(depth, kind, _detail(node), *place, marker, inlines)


def project(document: tree.Document, text: str) -> list[blocks.Block]:
    """Project the parser's tree.

    Args:
        document: The tree of an input.
        text: The decoded text of the input.

    Returns:
        The blocks of the tree, in document order.
    """
    lines = blocks.readable(text)
    found: list[blocks.Block] = []
    waiting = [
        (node, 0, place) for node, place in _starts(document.children, lines)
    ]
    waiting.reverse()
    while waiting:
        node, depth, place = waiting.pop()
        found.append(_block(node, depth, place, lines))
        if isinstance(node, tree.Paragraph | tree.Heading):
            continue
        inside = [
            (child, depth + 1, at)
            for child, at in _starts(node.children, lines)
        ]
        waiting += reversed(inside)
    return found
