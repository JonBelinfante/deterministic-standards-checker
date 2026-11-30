# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os


def func(value):
    return isinstance(value, os.PathLike)
