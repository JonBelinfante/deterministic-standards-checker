# python-kind: library
from dataclasses import dataclass


@dataclass
class Holder:
    left: int = 1
    name: str = 'a'
    nothing: object = None
    pair: tuple[int, int] = ()
