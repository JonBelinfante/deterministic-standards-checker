# python-kind: library
import subprocess


def func(a, b, name, path):
    subprocess.run(['ls'], check=True, timeout=5)
