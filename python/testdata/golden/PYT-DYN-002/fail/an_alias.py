# python-kind: library
import importlib as imp


def func(name):
    return imp.import_module(name)
