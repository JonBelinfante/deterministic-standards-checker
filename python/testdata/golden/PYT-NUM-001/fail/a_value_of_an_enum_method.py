# python-kind: library
from enum import Enum


class Colour(Enum):
    RED = 1

    def size(self):
        return 30
