# python-kind: library
from typing import TypeAlias
__all__ = ["f", "g", "C", "A", "B", "X", "Y"]


def f() -> None:
    pass


async def g() -> None:
    pass


class C:
    pass


type A = int
B: TypeAlias = int
X = 1
Y: int = 2
