# python-kind: library
"""A sample that breaks PYT-PERF-001."""

__all__ = ["func"]

def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    return sorted(items, reverse=True)[-1]
