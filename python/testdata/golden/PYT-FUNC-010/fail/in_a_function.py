# python-kind: library
import functools


def func(items):
    return functools.reduce(max, items)
