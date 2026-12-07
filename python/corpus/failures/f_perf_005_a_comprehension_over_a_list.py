# python-kind: library
"""A sample that breaks PYT-PERF-005."""

__all__ = ["func"]

def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    return [item for item in list(items)]
