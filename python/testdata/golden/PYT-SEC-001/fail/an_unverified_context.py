# python-kind: library
import ssl


def func(a, b, name, path):
    return ssl._create_unverified_context()
