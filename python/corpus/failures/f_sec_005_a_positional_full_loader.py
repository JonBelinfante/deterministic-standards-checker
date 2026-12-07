# python-kind: library
"""A sample that breaks PYT-SEC-005."""

__all__ = ["func"]

import yaml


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
    return yaml.load(first, yaml.FullLoader)
