# python-kind: library
"""The nodes below a node, in document order, and the parents of each.

The walk keeps its own stack, so a tree 10,000 levels deep is walked
with no recursion (design, section 4.5). It judges nothing.
"""

__all__ = ["below", "walk"]

from collections.abc import Iterator

from javacheck.syntax.tree import Node, child_nodes


def walk(root: Node) -> Iterator[tuple[Node, tuple[Node, ...]]]:
    """Walk the nodes below a node, each with its parents.

    Args:
        root: The node to start from. It is not yielded.

    Yields:
        Each node below the root in document order (a node before the
        nodes it holds) and its parents as a tuple, from the root to
        the direct parent.
    """
    path = [root]
    pending = [iter(child_nodes(root))]
    while pending:
        for child in pending[-1]:
            yield child, tuple(path)
            path.append(child)
            pending.append(iter(child_nodes(child)))
            break
        else:
            pending.pop()
            path.pop()


def below(root: Node) -> Iterator[Node]:
    """Walk the nodes below a node.

    Args:
        root: The node to start from. It is not yielded.

    Yields:
        Each node below the root in document order.
    """
    for found, _ in walk(root):
        yield found
