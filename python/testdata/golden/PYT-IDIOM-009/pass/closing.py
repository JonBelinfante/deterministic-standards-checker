# python-kind: library
from contextlib import closing


def func(name):
    with closing(open(name, encoding='utf-8')) as handle:
        return handle.read()
