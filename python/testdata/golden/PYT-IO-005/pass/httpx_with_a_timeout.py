# python-kind: library
import httpx


def func(a, b, name, path):
    return httpx.post(a, timeout=3)
