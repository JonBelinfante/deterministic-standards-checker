# python-kind: library
"""A sample that breaks PYT-SEC-002."""

__all__ = ["func"]

from hashlib import md5


def func(first: object, second: object, name: object, path: object) -> object:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.

    Returns:
        The result.
    """
    return md5(first)
