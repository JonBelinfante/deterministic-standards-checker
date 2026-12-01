# python-kind: library
"""A sample that breaks PYT-ERR-002."""

__all__ = ["func"]

def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    try:
        pass
    except Exception:
        try:
            pass
        except ValueError:
            raise
