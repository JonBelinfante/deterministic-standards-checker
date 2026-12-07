# python-kind: library
"""A sample that breaks PYT-ERR-008."""

__all__ = ["func"]

import sys


def func() -> None:
    """Do the sample."""
    sys.exit(1)
