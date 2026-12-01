# python-kind: library
import re as regex


def func(pattern):
    try:
        regex.compile(pattern)
    except regex.error:
        return False
    return True
