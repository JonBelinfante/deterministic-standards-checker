# python-kind: library
import re

PATTERN = re.compile(r'x')


def func(a):
    return PATTERN.match(a)
