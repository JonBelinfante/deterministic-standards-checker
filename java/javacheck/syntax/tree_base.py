# python-kind: library
"""The base of every node of the tree, and the walks that never recurse.

A node is a frozen data class with the index of its first and last
token. Python's own equality and representation of a data class recurse
into the fields, so a tree 10,000 levels deep would overflow the stack:
here equality is a loop, the representation shows the node alone, and
the hash reads the kind and the two indexes (design, sections 4.10 and
8a).
"""

__all__ = ["Node", "child_nodes", "node"]

from dataclasses import dataclass, fields

# The field names of each class, in declaration order, which is the
# order of the source text.
_NAMES: dict[type["Node"], tuple[str, ...]] = {}


def node(kind: type[object]) -> type[object]:
    """Make a class a frozen node, with the equality of the base.

    Args:
        kind: The class to decorate.

    Returns:
        The class as a frozen data class.
    """
    return dataclass(frozen=True, eq=False, repr=False)(kind)


def _names(kind: type["Node"]) -> tuple[str, ...]:
    if kind not in _NAMES:
        _NAMES[kind] = tuple(field.name for field in fields(kind))
    return _NAMES[kind]


def _parts(value: object) -> tuple[object, ...]:
    if isinstance(value, Node):
        return tuple(getattr(value, name) for name in _names(type(value)))
    return value if isinstance(value, tuple) else ()


@node
class Node:
    """A part of a Java file.

    Attributes:
        first: The index of the first token of the node.
        last: The index of the last token of the node.
    """

    first: int
    last: int
    may_be_empty = False

    def __post_init__(self) -> None:
        """Refuse indexes that cannot belong to a node.

        Raises:
            ValueError: An index is negative or the last is before the
                first. Only a node that may be empty, the unit of a
                file with no token, ends one before it starts.
        """
        floor = self.first - 1 if self.may_be_empty else self.first
        if self.first < 0 or self.last < floor:
            raise ValueError("a node must span tokens in order")

    def __eq__(self, other: object) -> bool:
        """Compare two trees with a loop and no recursion.

        Args:
            other: The object to compare with.

        Returns:
            True when both are the same kinds of node with equal fields.
        """
        pending = [(self, other)]
        while pending:
            left, right = pending.pop()
            if left is right:
                continue
            if type(left) is not type(right):
                return False
            if isinstance(left, (Node, tuple)):
                left_parts, right_parts = _parts(left), _parts(right)
                if len(left_parts) != len(right_parts):
                    return False
                pending.extend(zip(left_parts, right_parts, strict=True))
            elif left != right:
                return False
        return True

    def __hash__(self) -> int:
        """Hash the kind and the span, which equal trees share.

        Returns:
            The hash.
        """
        return hash((type(self).__name__, self.first, self.last))

    def __repr__(self) -> str:
        """Show the node alone: its kind, its span and its plain fields.

        Returns:
            The text, which is short whatever the depth of the tree.
        """
        shown = [
            f"{name}={getattr(self, name)!r}"
            for name in _names(type(self))
            if not isinstance(getattr(self, name), (Node, tuple))
        ]
        return f"{type(self).__name__}({', '.join(shown)})"


def child_nodes(parent: Node) -> tuple[Node, ...]:
    """Give the nodes directly below a node, in the order of the source.

    Args:
        parent: The node.

    Returns:
        Each node held in a field of the parent or in a tuple in a
        field, in field order. The fields are declared in the order of
        the source text.
    """
    found: list[Node] = []
    pending = list(reversed(_parts(parent)))
    while pending:
        value = pending.pop()
        if isinstance(value, Node):
            found.append(value)
        elif isinstance(value, tuple):
            pending.extend(reversed(value))
    return tuple(found)
