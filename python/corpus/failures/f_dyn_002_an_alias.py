# python-kind: library
"""A sample that breaks PYT-DYN-002."""

__all__ = ["func"]

import importlib as imp


def func(name: object) -> object:
    """Do the sample.

    Args:
        name: The name.

    Returns:
        The result.
    """
    return imp.import_module(name)
