# python-kind: library
"""A sample that breaks PYT-PERF-004."""

__all__ = ["func"]

def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    return all([item > 1 for item in items])
