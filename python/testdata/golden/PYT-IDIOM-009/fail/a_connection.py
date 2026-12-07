# python-kind: library
import sqlite3


def func(name):
    return sqlite3.connect(name)
