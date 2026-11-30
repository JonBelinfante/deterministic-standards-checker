# python-kind: library
import urllib.request


def func(a, b, name, path):
    return urllib.request.urlopen(a, timeout=5)
