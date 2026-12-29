# python-kind: library
"""The nodes below a node, in document order, and the parents of each.

The tree is walked once. The walk is kept as a list of the nodes in
document order, with the depth, the parent and the end of the subtree of
each, and every node remembers its place in it. Every rule that asks
for the nodes below a node, or for the nodes of some kinds, reads that
list and does not walk the tree again (Java decision 008, reading 30).

The walk keeps its own stack, so a tree 10,000 levels deep is walked
with no recursion (design, section 4.5). It judges nothing, and the tree
is not changed: the place of a node is a note that is derived from the
tree and read by nothing else.
"""

__all__ = ["below", "matching", "walk"]

from bisect import bisect_left
from collections.abc import Iterator

from javacheck.syntax.tree_base import Node, child_nodes

NO_PARENT = -1


class _Order:
    """The nodes of one walk, in document order.

    Attributes:
        nodes: The nodes, the root first.
        depth: The number of parents of each node.
        parent: The position of the parent of each node, or -1.
        end: The position after the last node below each node.
        kinds: For each class of node, the positions of its nodes.
    """

    def __init__(self, root: Node) -> None:
        """Walk the tree from the root and note the place of each node.

        Args:
            root: The node to start from. It is the first node.
        """
        self.nodes: list[Node] = []
        self.depth: list[int] = []
        self.parent: list[int] = []
        self.end: list[int] = []
        self.kinds: dict[type[Node], list[int]] = {}
        self.add(root, NO_PARENT, 0)
        above = [0]
        pending = [iter(child_nodes(root))]
        while pending:
            child = next(pending[-1], None)
            if child is None:
                self.end[above.pop()] = len(self.nodes)
                pending.pop()
            else:
                above.append(self.add(child, above[-1], len(above)))
                pending.append(iter(child_nodes(child)))

    def add(self, node: Node, parent: int, depth: int) -> int:
        """Add a node at the end and note where it is.

        Args:
            node: The node.
            parent: The position of its parent, or -1.
            depth: The number of its parents.

        Returns:
            The position of the node.
        """
        position = len(self.nodes)
        self.nodes.append(node)
        self.depth.append(depth)
        self.parent.append(parent)
        self.end.append(position + 1)
        self.kinds.setdefault(type(node), []).append(position)
        object.__setattr__(node, "_place", (self, position))
        return position

    def parents(
        self, wanted: Iterator[int], first: int
    ) -> Iterator[tuple[Node, tuple[Node, ...]]]:
        """Give the nodes at some positions, each with its parents.

        The positions must rise, and none is the first node of the walk.
        The parents are kept as a path that follows the nodes asked for,
        so each node of the tree joins and leaves the path once. The
        first node of the walk is always on the path.

        Args:
            wanted: The positions of the nodes, in rising order.
            first: The position of the root, whose parents are left out.

        Yields:
            Each node and its parents as a tuple, from the root to the
            direct parent.
        """
        base = self.depth[first]
        path = [0]
        trail = [self.nodes[0]]
        for position in wanted:
            above = self.parent[position]
            chain: list[int] = []
            while not self.on(path, above):
                chain.append(above)
                above = self.parent[above]
            keep = self.depth[above] + 1
            del path[keep:], trail[keep:]
            path.extend(reversed(chain))
            trail.extend(self.nodes[each] for each in reversed(chain))
            yield self.nodes[position], tuple(trail[base:])

    def on(self, path: list[int], position: int) -> bool:
        """Say whether a position is on a path.

        Args:
            path: The positions of the nodes from the root, one for
                each depth.
            position: The position to look for.

        Returns:
            True when it is on the path.
        """
        place = self.depth[position]
        return place < len(path) and path[place] == position


def _placed(root: Node) -> tuple[_Order, int]:
    # Find the walk that holds a node, or make one.
    #
    # Args:
    #     root: The node.
    #
    # Returns:
    #     The walk and the position of the node in it.
    placed = getattr(root, "_place", None)
    if placed is None:
        placed = (_Order(root), 0)
    return placed


def walk(root: Node) -> Iterator[tuple[Node, tuple[Node, ...]]]:
    """Walk the nodes below a node, each with its parents.

    Args:
        root: The node to start from. It is not yielded.

    Returns:
        An iterator of each node below the root in document order (a
        node before the nodes it holds) and its parents as a tuple,
        from the root to the direct parent.
    """
    order, first = _placed(root)
    return order.parents(iter(range(first + 1, order.end[first])), first)


def matching(
    root: Node, kinds: tuple[type[Node], ...]
) -> Iterator[tuple[Node, tuple[Node, ...]]]:
    """Walk the nodes below a node that are of some kinds.

    Args:
        root: The node to start from. It is not yielded.
        kinds: The classes to keep. A node of a subclass is kept.

    Returns:
        An iterator of each node below the root that is of one of the
        kinds, in document order, and its parents as a tuple, from the
        root to the direct parent.
    """
    order, first = _placed(root)
    stop = order.end[first]
    found: list[int] = []
    for kind, positions in order.kinds.items():
        if issubclass(kind, kinds):
            start = bisect_left(positions, first + 1)
            found.extend(positions[start : bisect_left(positions, stop)])
    found.sort()
    return order.parents(iter(found), first)


def below(root: Node) -> Iterator[Node]:
    """Walk the nodes below a node.

    Args:
        root: The node to start from. It is not yielded.

    Returns:
        An iterator of each node below the root in document order.
    """
    order, first = _placed(root)
    return iter(order.nodes[first + 1 : order.end[first]])
