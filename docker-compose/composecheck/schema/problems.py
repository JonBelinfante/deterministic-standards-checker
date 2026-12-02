# python-kind: library
"""A problem: one place in the file that does not match the schema, at the line and column of the offending key or value
(design 4.11, P3-6). The validator reports every problem; they are ordered so the output is the same every run."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Problem:
    # where in the file, as a pointer such as /services/web/ports (""
    # for the whole file)
    path: str
    message: str
    line: int  # 1-based
    column: int  # 1-based, in bytes


def child(path: str, key: str) -> str:
    return f"{path}/{key}"


def ordered(problems: Iterable[Problem]) -> list[Problem]:
    return sorted(
        problems, key=lambda p: (p.line, p.column, p.path, p.message)
    )
