# python-kind: library
"""A sample that breaks PYT-PERF-006."""

__all__ = ["func"]

def func(items: object, out: object) -> object:
    """Do the sample.

    Args:
        items: The items.
        out: The out.

    Returns:
        The result.
    """
    for item in items:
        out += str(item)
    return out
