# python-kind: library
import subprocess


def func(a, b, name, path):
    subprocess.run(a, check=True, timeout=3)
