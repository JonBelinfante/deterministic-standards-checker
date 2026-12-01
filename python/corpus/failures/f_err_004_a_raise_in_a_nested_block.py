# python-kind: library
"""A sample that breaks PYT-ERR-004."""

__all__ = ["func"]

def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    try:
        pass
    except ValueError:
        if first:
            raise KeyError(first)
