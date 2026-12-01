# python-kind: library
import re


def func(pattern):
    try:
        re.compile(pattern)
    except (re.error, ValueError):
        return False
    return True
