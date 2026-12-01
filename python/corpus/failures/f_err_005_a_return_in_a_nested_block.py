# python-kind: library
"""A sample that breaks PYT-ERR-005."""

__all__ = ["func"]

def func(first: object) -> object:
    """Do the sample.

    Args:
        first: The first.

    Returns:
        The result.
    """
    try:
        pass
    finally:
        if first:
            return first
