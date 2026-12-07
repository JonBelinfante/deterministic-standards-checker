# python-kind: library
import subprocess


def func(a, b, name, path):
    subprocess.call(f'ls {a}')
