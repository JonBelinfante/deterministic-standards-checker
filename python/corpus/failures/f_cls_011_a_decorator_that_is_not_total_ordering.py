# python-kind: library
"""A sample that breaks PYT-CLS-011."""

__all__ = ["Holder"]

import functools


@functools.cache
class Holder:
    """Do the sample."""
    def __lt__(self, other: object) -> object:
        return True
