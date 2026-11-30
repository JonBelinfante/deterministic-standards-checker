# python-kind: library
import httpx


def func(a, b, name, path):
    return httpx.stream('GET', a)
