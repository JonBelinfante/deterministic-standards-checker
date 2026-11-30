# python-kind: library
import functools


@functools.total_ordering
class Holder:
    def __lt__(self, other):
        return True
