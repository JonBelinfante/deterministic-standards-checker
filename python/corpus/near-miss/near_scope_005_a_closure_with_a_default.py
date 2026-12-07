# python-kind: library
"""A function made in a loop that binds the value."""

__all__ = ["adders"]

from collections.abc import Callable


def adders(limit: int) -> list[Callable[[int], int]]:
    """Make functions that add one number each.

    Args:
        limit: How many functions.

    Returns:
        The functions.
    """
    return [lambda value, step=step: value + step for step in range(limit)]
