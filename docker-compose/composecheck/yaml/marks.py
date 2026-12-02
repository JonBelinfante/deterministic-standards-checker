# python-kind: library
"""Marks: where a file uses an anchor, an alias, a merge key or a second document. STRUCT-007 reports them. They are
recorded, never resolved (PRD section 14; design 4.8)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

KINDS = ("anchor", "alias", "merge", "document")


@dataclass(frozen=True)
class Mark:
    kind: str
    line: int  # 1-based
    column: int  # 1-based, in bytes
    detail: str


class MarkList:
    def __init__(self) -> None:
        self._items = []

    def add(self, kind: str, line: int, column: int, detail: str = "") -> None:
        if kind not in KINDS:
            raise ValueError(f"unknown mark kind {kind!r}")
        self._items.append(Mark(kind, line, column, detail))

    def __iter__(self) -> Iterator[Mark]:
        return iter(self._items)

    def __len__(self) -> int:
        return len(self._items)
