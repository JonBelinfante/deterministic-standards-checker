# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os


def func(path=os.sep):
    return path
