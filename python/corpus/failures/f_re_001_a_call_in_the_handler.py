# python-kind: library
"""A sample that breaks PYT-RE-001."""

__all__ = ["func"]

import re


def func(pattern: object) -> None:
    """Do the sample.

    Args:
        pattern: The pattern.
    """
    try:
        pass
    except re.error:
        re.compile(pattern)
