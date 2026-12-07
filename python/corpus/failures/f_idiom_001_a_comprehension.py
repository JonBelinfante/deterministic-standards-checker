# python-kind: library
"""A sample that breaks PYT-IDIOM-001."""

__all__ = ["func"]

def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    return [index for index in range(len(items))]
