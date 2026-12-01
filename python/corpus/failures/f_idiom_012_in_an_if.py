# python-kind: library
"""A sample that breaks PYT-IDIOM-012."""

__all__ = ["func"]

def func(first: object, second: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
    """
    if not first in second:
        pass
