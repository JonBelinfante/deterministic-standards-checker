# python-kind: library
"""A sample that breaks PYT-PERF-002."""

__all__ = ["func"]

def func(item: object) -> object:
    """Do the sample.

    Args:
        item: The item.

    Returns:
        The result.
    """
    return item in [-1, 1]
