# python-kind: library
"""A sample that breaks PYT-SEC-007."""

__all__ = ["func"]

from xml.etree.ElementTree import fromstring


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
    return fromstring(first)
