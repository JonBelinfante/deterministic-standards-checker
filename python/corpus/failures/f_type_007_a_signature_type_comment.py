# python-kind: library
"""A sample that breaks PYT-TYPE-007."""

__all__ = ["func"]

def func(first: object) -> object:
    # type: (int) -> str
    """Do the sample.

    Args:
        first: The first.

    Returns:
        The result.
    """
    return str(first)
