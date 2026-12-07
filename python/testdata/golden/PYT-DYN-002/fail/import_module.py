# python-kind: library
import importlib


def func(name):
    return importlib.import_module(name)
