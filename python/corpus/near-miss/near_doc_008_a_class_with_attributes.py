# python-kind: library
"""A class that lists its attributes."""

__all__ = ["Counter"]

class Counter:
    """A counter.

    Attributes:
        total: What has been counted.
    """

    def __init__(self) -> None:
        """Start at zero."""
        self.total = 0

    def add(self) -> None:
        """Count one more."""
        self.total += 1
