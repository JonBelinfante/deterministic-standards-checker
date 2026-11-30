# python-kind: library
import functools


class Holder:
    @staticmethod
    @functools.cache
    def helper():
        pass
