# python-kind: library
"""A sample that breaks PYT-TYPE-009."""

__all__ = ["func"]

from collections.abc import Callable


def func(first: Callable) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    pass
