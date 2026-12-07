# python-kind: library
import re


def func(pattern):
    try:
        pass
    except re.error:
        re.compile(pattern)
