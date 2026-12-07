# python-kind: library
from collections.abc import Callable, Sequence


def func(a: list[int], b: dict[str, int], c: tuple[int, ...]) -> Callable[[int], Sequence[int]]:
    return lambda value: [value]
