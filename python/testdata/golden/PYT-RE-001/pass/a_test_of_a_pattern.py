# python-kind: library
import re


def func(pattern):
    try:
        re.compile(pattern)
    except re.error:
        return False
    return True
