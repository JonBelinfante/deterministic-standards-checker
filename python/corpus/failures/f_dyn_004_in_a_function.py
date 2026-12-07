# python-kind: library
"""A sample that breaks PYT-DYN-004."""

__all__ = ["func"]

import os


def func() -> None:
    """Do the sample."""
    os.sep = "x"
