# python-kind: library
import ssl


def func(a, b, name, path):
    a.verify_mode = ssl.CERT_REQUIRED
