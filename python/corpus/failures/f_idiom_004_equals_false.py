# python-kind: library
"""A sample that breaks PYT-IDIOM-004."""

__all__ = ["func"]

def func(first: object) -> object:
    """Do the sample.

    Args:
        first: The first.

    Returns:
        The result.
    """
    return first == False
