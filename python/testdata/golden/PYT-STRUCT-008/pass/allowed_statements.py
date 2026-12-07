#!/usr/bin/env python3
# python-kind: script
import sys
from typing import TYPE_CHECKING, TypeAlias

LIMIT = 3
NAMES: tuple[str, ...] = ("a", "b")
LOW, HIGH = 1, 2
type Pair = tuple[int, int]
Alias: TypeAlias = int
__all__ = ["main"]

if TYPE_CHECKING:
    import os


class Thing:
    pass


async def go() -> None:
    return None


def main() -> int:
    return 0


if __name__ == "__main__":
    sys.exit(main())
