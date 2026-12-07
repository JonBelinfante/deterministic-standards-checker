# python-kind: library
"""A generator that documents Yields."""

__all__ = ["countdown"]

from collections.abc import Iterator


def countdown(start: int) -> Iterator[int]:
    """Count down to one.

    Args:
        start: Where to begin.

    Yields:
        Each number, down to one.
    """
    while start > 0:
        yield start
        start -= 1
