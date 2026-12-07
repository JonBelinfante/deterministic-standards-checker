# python-kind: library
import functools


@functools.cache
class Holder:
    def __lt__(self, other):
        return True
