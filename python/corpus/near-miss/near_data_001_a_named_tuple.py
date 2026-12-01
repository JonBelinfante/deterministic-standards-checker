# python-kind: library
"""A named tuple."""

__all__ = ["Point"]

from typing import NamedTuple


class Point(NamedTuple):
    """A point.

    Attributes:
        x: The distance across.
        y: The distance up.
    """

    x: float
    y: float
