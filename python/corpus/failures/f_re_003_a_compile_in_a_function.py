# python-kind: library
"""A sample that breaks PYT-RE-003."""

__all__ = ["func"]

import re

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
    return re.compile(r"x")
