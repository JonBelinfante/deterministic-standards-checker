# python-kind: library
import hashlib


def func(a, b, name, path):
    return hashlib.md5(a, usedforsecurity=False)
