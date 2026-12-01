# python-kind: library
"""A sample that breaks PYT-IDIOM-006."""

__all__ = ["func"]

def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    return list(filter(lambda item: item > 1, items))
