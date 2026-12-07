# python-kind: library
"""A sample that breaks PYT-IO-002."""

__all__ = ["func"]

import subprocess


def func(first: object, second: object, name: object, path: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.
    """
    subprocess.Popen("ls " + first)
