# python-kind: library
from ssl import _create_unverified_context


def func(a, b, name, path):
    return _create_unverified_context()
