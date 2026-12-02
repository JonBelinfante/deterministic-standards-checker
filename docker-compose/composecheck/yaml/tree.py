# python-kind: library
"""The tree that a parsed file becomes.

It holds mappings, sequences and scalars, each with the line and byte
column where it starts. Anchors are not kept (they are marks). Aliases
are kept as written and never resolved (PRD section 14).
"""

from __future__ import annotations

__all__ = ["Alias", "Mapping", "Node", "Scalar", "Sequence"]

from collections.abc import Iterator
from dataclasses import dataclass, field


@dataclass
class Node:
    """A node of the tree.

    Attributes:
        line: The line, counted from 1.
        column: The column, counted from 1, in bytes.
    """

    line: int
    column: int


@dataclass
class Scalar(Node):
    """A single value.

    Attributes:
        value: The text.
        style: `plain`, `single`, `double`, `literal`, `folded`, or
            `empty` when no value is written.
    """

    value: str = ""
    style: str = "plain"


@dataclass
class Alias(Node):
    """A reference to an anchor, kept as written.

    Attributes:
        name: The name of the anchor.
    """

    name: str = ""


@dataclass
class Mapping(Node):
    """Keys with values, in file order.

    Attributes:
        entries: The key and value pairs.
    """

    entries: list[tuple[Scalar, Node]] = field(default_factory=list)
    _index: dict[str, Node] = field(
        default_factory=dict, repr=False, compare=False
    )

    def add(self, key: Scalar, value: Node) -> None:
        """Add one entry.

        Args:
            key: The key.
            value: The value.
        """
        self.entries.append((key, value))
        self._index[key.value] = value

    def get(self, key: str) -> Node | None:
        """Read the value of a key.

        Args:
            key: The key.

        Returns:
            The value, or None when there is none.
        """
        return self._index.get(key)

    def __contains__(self, key: str) -> bool:
        """Say whether the mapping has a key.

        Args:
            key: The key.

        Returns:
            True when it has.
        """
        return key in self._index

    def keys(self) -> list[str]:
        """Read the keys.

        Returns:
            The text of each key, in file order.
        """
        return [key.value for key, _ in self.entries]

    def items(self) -> list[tuple[str, Node]]:
        """Read the entries.

        Returns:
            The text of each key with its value, in file order.
        """
        return [(key.value, value) for key, value in self.entries]

    def __len__(self) -> int:
        """Count the entries.

        Returns:
            The number of entries.
        """
        return len(self.entries)


@dataclass
class Sequence(Node):
    """Items in file order.

    Attributes:
        items: The items.
    """

    items: list[Node] = field(default_factory=list)

    def append(self, item: Node) -> None:
        """Add one item.

        Args:
            item: The item.
        """
        self.items.append(item)

    def __len__(self) -> int:
        """Count the items.

        Returns:
            The number of items.
        """
        return len(self.items)

    def __iter__(self) -> Iterator[Node]:
        """Read the items in order.

        Returns:
            An iterator of the items.
        """
        return iter(self.items)
