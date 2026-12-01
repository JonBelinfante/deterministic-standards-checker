# python-kind: library
"""A sample that breaks PYT-ERR-010."""

__all__ = ["func"]

import builtins


def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    raise builtins.Exception(first)
