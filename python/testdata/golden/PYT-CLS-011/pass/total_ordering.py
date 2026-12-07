# python-kind: library
from functools import total_ordering


@total_ordering
class Holder:
    def __lt__(self, other):
        return True
