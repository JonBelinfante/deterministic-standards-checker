# python-kind: library
"""A sample that breaks PYT-NAME-011."""

__all__ = ["func"]

def func(other: object) -> None:
    """Do the sample.

    Args:
        other: The other.
    """
    other.__secret = 1
