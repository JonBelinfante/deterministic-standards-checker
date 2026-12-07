# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import functools


@functools.cache
def func():
    pass
