# python-kind: library
"""The tree a parsed file becomes: mappings, sequences and scalars, each with the line and byte column where it starts.

Anchors are not kept (they are marks). Aliases are kept as written and never resolved (PRD section 14).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterator


@dataclass
class Node:
    line: int  # 1-based
    column: int  # 1-based, in bytes


@dataclass
class Scalar(Node):
    value: str = ""
    # plain, single, double, literal, folded, or empty (no value
    # written)
    style: str = "plain"


@dataclass
class Alias(Node):
    name: str = ""


@dataclass
class Mapping(Node):
    entries: list[tuple[Scalar, Any]] = field(default_factory=list)
    _index: dict = field(default_factory=dict, repr=False, compare=False)

    def add(self, key: Scalar, value: Any) -> None:
        self.entries.append((key, value))
        self._index[key.value] = value

    def get(self, key: str) -> Any | None:
        return self._index.get(key)

    def __contains__(self, key: str) -> bool:
        return key in self._index

    def keys(self) -> list[str]:
        return [key.value for key, _ in self.entries]

    def items(self) -> list[tuple[str, Any]]:
        return [(key.value, value) for key, value in self.entries]

    def __len__(self) -> int:
        return len(self.entries)


@dataclass
class Sequence(Node):
    items: list[Any] = field(default_factory=list)

    def append(self, item: Any) -> None:
        self.items.append(item)

    def __len__(self) -> int:
        return len(self.items)

    def __iter__(self) -> Iterator[Any]:
        return iter(self.items)
