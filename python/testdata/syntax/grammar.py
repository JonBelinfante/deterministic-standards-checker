# python-kind: library
"""Constructs of Python 3.12 that the syntax tests read on every version."""

import asyncio
import dataclasses
from collections import defaultdict
from typing import TypeVar, overload

__all__ = ["Box", "run", "total"]

type Pair[T] = tuple[T, T]
Number = TypeVar("Number", int, float)


@dataclasses.dataclass(frozen=True)
class Box[T]:
    """A box with one value."""

    value: T

    def map[U](self, function) -> "Box[U]":
        return Box(function(self.value))


@overload
def total(items: list[int]) -> int: ...
@overload
def total(items: list[float]) -> float: ...
def total(items):
    """Add the items."""
    result = 0
    for index, item in enumerate(items):
        if (doubled := item * 2) > 10 and index % 2 == 0:
            result += doubled
        elif item < 0:
            continue
        else:
            result -= 1
    else:
        result += 0
    return result


async def run(names: list[str]) -> dict[str, int]:
    counts = defaultdict(int)
    async with asyncio.Lock():
        for name in names:
            counts[name] += len(name)
    return {key: value for key, value in counts.items() if value > 1}


def describe(value) -> str:
    match value:
        case 0 | 1:
            return "small"
        case [first, *rest] if rest:
            return f"{first!r} and {len(rest):>3} more"
        case {"key": item}:
            return f"{item=}"
        case str() as text:
            return text
        case _:
            return "other"


def guarded(path):
    try:
        with open(path, encoding="utf-8") as handle, open(path) as other:
            return handle.read() + other.read()
    except (OSError, ValueError) as error:
        raise RuntimeError("failed") from error
    finally:
        pass


class Unicode:
    """Characters of more than one byte: é ü 日本語 🙂."""

    names = ["é", "ü", "日本語", "🙂"]
    text = "naïve café"

    def width(self) -> int:
        return sum(len(name) for name in self.names) + len("🙂") * 2


lambda_total = lambda a, b=2, *args, key=None, **kw: (a, b, args, key, kw)
matrix = [[x * y for y in range(3) if y] for x in range(3) if x]
numbers = 1_000, 0x_ff, 0o7, 0b1, 1e3, 2j, 1_0.0_1
strings = b"bytes", r"raw\d", "implicit" "join", f"{numbers[0]:,}", """tri
ple"""
