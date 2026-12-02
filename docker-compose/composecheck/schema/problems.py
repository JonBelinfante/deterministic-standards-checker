# python-kind: library
"""A problem: one place in the file that does not match the schema.

It carries the line and column of the offending key or value (design
4.11, P3-6). The validator reports every problem; they are ordered so
the output is the same every run.
"""

from __future__ import annotations

__all__ = ["Problem", "child", "ordered"]

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Problem:
    """One place that does not match the schema.

    Attributes:
        path: Where in the file, as a pointer such as
            /services/web/ports; empty for the whole file.
        message: What is wrong.
        line: The line, counted from 1.
        column: The column, counted from 1, in bytes.
    """

    path: str
    message: str
    line: int
    column: int


def child(path: str, key: str) -> str:
    """Extend a pointer by one step.

    Args:
        path: The pointer.
        key: The step.

    Returns:
        The longer pointer.
    """
    return f"{path}/{key}"


def ordered(problems: Iterable[Problem]) -> list[Problem]:
    """Put problems in file order.

    Args:
        problems: The problems.

    Returns:
        A sorted list.
    """
    return sorted(
        problems,
        key=lambda item: (item.line, item.column, item.path, item.message),
    )
