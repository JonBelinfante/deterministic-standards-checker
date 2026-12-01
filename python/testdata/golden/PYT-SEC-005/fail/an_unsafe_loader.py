# python-kind: library
import yaml


def func(a, b, name, path):
    return yaml.load(a, Loader=yaml.UnsafeLoader)
