# python-kind: library
"""The one entry point of the syntax module: bytes in, a result out.

A file is in one of two states (design 4.10). Bytes that are UTF-8,
with or without a byte order mark, give a document: the blocks first,
and then the inlines of every paragraph and heading, because a reference
link can use a definition that stands later in the file. Bytes that are
not UTF-8 give no document and the error `ENCODING` (Markdown decision
005). That is the only error: every UTF-8 text is a CommonMark
document.
"""

__all__ = ["ENCODING", "Parsed", "parse"]

from dataclasses import dataclass, replace

from markdowncheck.syntax import (
    containers,
    decode,
    front_matter,
    inlines,
    tree,
)

ENCODING = "encoding"


@dataclass(frozen=True)
class Parsed:
    """Everything the rules need to know about the syntax of a file.

    Attributes:
        decoded: The text of the file and the faults of its bytes.
        document: The tree of the file, or None when it does not parse.
        error: Why the file does not parse, which is `ENCODING`, or
            None.
    """

    decoded: decode.Decoded
    document: tree.Document | None
    error: str | None


def _nodes(document: tree.Document) -> list[tree.Node]:
    """List the blocks of a tree, so that it can be rebuilt bottom up.

    Args:
        document: The block structure of a file.

    Returns:
        Every block, each after all the blocks inside it, and the blocks
        inside one block in document order.
    """
    # A tree can be as deep as its file (Markdown decision 010), so the
    # walk does not recurse.
    found: list[tree.Node] = []
    waiting: list[tree.Node] = [document]
    while waiting:
        node = waiting.pop()
        found.append(node)
        waiting += node.children
    found.reverse()
    return found


def _finished(
    node: tree.Node, built: list[tree.Node], defined: frozenset[str]
) -> tree.Node:
    """Give one block with its inlines, or with its finished blocks.

    Args:
        node: The block, as the block structure has it.
        built: The blocks that are finished and have no parent yet.
            Those inside `node` are the last of them, and are taken
            out.
        defined: The labels of the whole document.

    Returns:
        The block with its children as the finished tree has them.
    """
    if isinstance(node, tree.Paragraph | tree.Heading):
        return replace(node, children=inlines.parse(node.lines, defined))
    if not node.children:
        return node
    first = len(built) - len(node.children)
    children = tuple(built[first:])
    del built[first:]
    return replace(node, children=children)


def _with_inlines(document: tree.Document) -> tree.Document:
    """Read the inlines of every paragraph and heading of a document.

    Args:
        document: The block structure of a file.

    Returns:
        The same blocks, each paragraph and heading with its inlines.
    """
    defined = inlines.labels_of(document)
    *inside, root = _nodes(document)
    built: list[tree.Node] = []
    for node in inside:
        finished = _finished(node, built, defined)
        built.append(finished)
    return replace(root, children=tuple(built))


def parse(data: bytes) -> Parsed:
    """Read the syntax of a file.

    Nothing here raises for any bytes.

    Args:
        data: The bytes of the file.

    Returns:
        The text and the tree, or the error when the bytes are not valid
        UTF-8.
    """
    decoded = decode.decode(data)
    if decoded.not_utf8:
        return Parsed(decoded, None, ENCODING)
    document = containers.parse(front_matter.mask(decoded.text))
    return Parsed(decoded, _with_inlines(document), None)
