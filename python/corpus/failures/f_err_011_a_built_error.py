# python-kind: library
"""A sample that breaks PYT-ERR-011."""

__all__ = ["func"]

def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    ValueError(first)
