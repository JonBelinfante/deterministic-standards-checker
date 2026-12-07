# python-kind: library
from typing import NamedTuple, NewType, TypeVar

Number = TypeVar('Number')
UserId = NewType('UserId', int)
Point = NamedTuple('Point', [])
