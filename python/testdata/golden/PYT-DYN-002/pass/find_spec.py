# python-kind: library
import importlib.util


def func(name):
    return importlib.util.find_spec(name)
