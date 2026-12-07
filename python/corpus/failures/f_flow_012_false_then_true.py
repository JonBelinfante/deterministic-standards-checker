# python-kind: library
"""A sample that breaks PYT-FLOW-012."""

__all__ = ["func"]

def func(first: object) -> object:
    """Do the sample.

    Args:
        first: The first.

    Returns:
        The result.
    """
    if first:
        return False
    return True
