# python-kind: library
from typing import TypeVar

T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')


def first[S](items: list[S]) -> S:
    return items[0]
