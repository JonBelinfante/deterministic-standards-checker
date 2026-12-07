# python-kind: library
import subprocess


def func(a, b, name, path):
    subprocess.check_output('ls %s' % a)
