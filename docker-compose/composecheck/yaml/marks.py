# python-kind: library
"""Where a file uses an anchor, alias, merge key or second document.

STRUCT-007 reports them. They are recorded, never resolved (PRD section
14; design 4.8).
"""

from __future__ import annotations

__all__ = ["KINDS", "Mark", "MarkList"]

from collections.abc import Iterator
from dataclasses import dataclass

KINDS = ("anchor", "alias", "merge", "document")


@dataclass(frozen=True)
class Mark:
    """One use of a construct that is only recorded.

    Attributes:
        kind: One of KINDS.
        line: The line, counted from 1.
        column: The column, counted from 1, in bytes.
        detail: The name or a description.
    """

    kind: str
    line: int
    column: int
    detail: str


class MarkList:
    """The marks of one file, in the order they were read."""

    def __init__(self) -> None:
        """Start with no marks."""
        self._items: list[Mark] = []

    def add(self, kind: str, line: int, column: int, detail: str = "") -> None:
        """Record one mark.

        Args:
            kind: One of KINDS.
            line: The line, counted from 1.
            column: The column, counted from 1, in bytes.
            detail: The name or a description.

        Raises:
            ValueError: The kind is unknown.
        """
        if kind not in KINDS:
            raise ValueError(f"unknown mark kind {kind!r}")
        self._items.append(Mark(kind, line, column, detail))

    def __iter__(self) -> Iterator[Mark]:
        """Read the marks in order.

        Returns:
            An iterator of the marks.
        """
        return iter(self._items)

    def __len__(self) -> int:
        """Count the marks.

        Returns:
            The number of marks.
        """
        return len(self._items)
