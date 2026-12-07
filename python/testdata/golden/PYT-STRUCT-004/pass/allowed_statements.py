# python-kind: library
"""Doc."""
__all__ = ["Thing", "run"]

from typing import TYPE_CHECKING, TypeAlias

LIMIT = 3
NAMES: tuple[str, ...] = ("a", "b")
LOW, HIGH = 1, 2
type Pair = tuple[int, int]
Alias: TypeAlias = int
__all__ += ["x"]

if TYPE_CHECKING:
    import os


class Thing:
    pass


async def go() -> None:
    return None


def run() -> int:
    return 0
