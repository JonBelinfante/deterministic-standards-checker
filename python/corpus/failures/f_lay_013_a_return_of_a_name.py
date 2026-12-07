# python-kind: library
"""A sample that breaks PYT-LAY-013."""

__all__ = ["f"]

def f(value: object, other: object) -> object:
    """Do the sample.

    Args:
        value: The value.
        other: The other.

    Returns:
        The result.
    """
    return (value)
