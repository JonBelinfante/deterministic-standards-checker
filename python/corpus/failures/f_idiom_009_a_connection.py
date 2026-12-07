# python-kind: library
"""A sample that breaks PYT-IDIOM-009."""

__all__ = ["func"]

import sqlite3


def func(name: object) -> object:
    """Do the sample.

    Args:
        name: The name.

    Returns:
        The result.
    """
    return sqlite3.connect(name)
