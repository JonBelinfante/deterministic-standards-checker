# python-kind: library
"""A sample that breaks PYT-IO-004."""

__all__ = ["func"]

from os import system


def func(first: object, second: object, name: object, path: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.
    """
    system(first)
