# python-kind: library
from dataclasses import dataclass


@dataclass
class Holder:
    items: set[int] = set()
