# python-kind: library
from dataclasses import dataclass


@dataclass(frozen=True)
class Holder:
    items: list[int] = []
