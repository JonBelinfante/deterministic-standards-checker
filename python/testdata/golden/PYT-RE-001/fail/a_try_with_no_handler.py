# python-kind: library
import re


def func(pattern):
    try:
        re.compile(pattern)
    finally:
        pass
