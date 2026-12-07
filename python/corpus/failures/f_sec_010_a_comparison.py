# python-kind: library
"""A sample that breaks PYT-SEC-010."""

__all__ = ["func"]

def func(first: object) -> object:
    """Do the sample.

    Args:
        first: The first.

    Returns:
        The result.
    """
    return first == "0.0.0.0"
