# python-kind: library
"""A sample that breaks PYT-IO-003."""

__all__ = ["func"]

import subprocess as sp


def func(first: object, second: object, name: object, path: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.
    """
    sp.run(first)
