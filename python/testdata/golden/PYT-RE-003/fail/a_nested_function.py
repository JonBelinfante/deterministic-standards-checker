# python-kind: library
import re

def func():
    def inner(a):
        return re.search(r'x', a)
    return inner
