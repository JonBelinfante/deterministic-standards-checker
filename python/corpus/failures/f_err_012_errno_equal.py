# python-kind: library
"""A sample that breaks PYT-ERR-012."""

__all__ = ["func"]

def func(exc: object) -> object:
    """Do the sample.

    Args:
        exc: The exc.

    Returns:
        The result.
    """
    return exc.errno == 2
