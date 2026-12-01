# python-kind: library
"""A sample that breaks PYT-FUNC-004."""

__all__ = ["func"]

def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    if first:
        for item in first:
            while item:
                with item:
                    pass
