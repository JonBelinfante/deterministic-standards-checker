# python-kind: library
from importlib import import_module


def func(name):
    return import_module(name)
