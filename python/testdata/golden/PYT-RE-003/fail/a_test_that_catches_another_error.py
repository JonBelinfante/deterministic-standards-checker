# python-kind: library
import re


def func(pattern):
    try:
        re.compile(pattern)
    except ValueError:
        return False
    return True
