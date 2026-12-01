# python-kind: library
import yaml
from yaml import SafeLoader


def func(a, b, name, path):
    return yaml.load(a, Loader=SafeLoader)
