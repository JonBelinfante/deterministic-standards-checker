# python-kind: library
import hashlib


def func(a, b, name, path):
    return hashlib.sha1(a, usedforsecurity=False)
