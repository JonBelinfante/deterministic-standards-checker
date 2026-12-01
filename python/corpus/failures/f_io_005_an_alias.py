# python-kind: library
"""A sample that breaks PYT-IO-005."""

__all__ = ["func"]

import requests as rq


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
    return rq.get(first)
