# python-kind: library
import requests


def func(a, b, name, path):
    return requests.post(a, data=b)
