# python-kind: library
"""A sample that breaks PYT-IDIOM-003."""

__all__ = ["func"]

import os


def func(name: object) -> object:
    """Do the sample.

    Args:
        name: The name.

    Returns:
        The result.
    """
    return os.path.join(name, "a")
