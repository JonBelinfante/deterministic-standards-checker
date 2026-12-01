# python-kind: library
import requests


def func(a, b, name, path):
    return requests.get(a, verify=False)
