# python-kind: library
"""A sample that breaks PYT-IDIOM-011."""

__all__ = ["func"]

def func(first: object, second: object, third: object) -> object:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        third: The third.

    Returns:
        The result.
    """
    return first < second + 1 and second + 1 < third
