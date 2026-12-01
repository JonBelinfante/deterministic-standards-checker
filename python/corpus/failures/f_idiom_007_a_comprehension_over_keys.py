# python-kind: library
"""A sample that breaks PYT-IDIOM-007."""

__all__ = ["func"]

def func(table: object) -> object:
    """Do the sample.

    Args:
        table: The table.

    Returns:
        The result.
    """
    return [key for key in table.keys()]
