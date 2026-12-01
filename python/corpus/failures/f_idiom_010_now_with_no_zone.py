# python-kind: library
"""A sample that breaks PYT-IDIOM-010."""

__all__ = ["func"]

from datetime import datetime


def func() -> object:
    """Do the sample.

    Returns:
        The result.
    """
    return datetime.now()
