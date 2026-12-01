# python-kind: library
"""A sample that breaks PYT-FLOW-011."""

__all__ = ["func"]

def func(first: object, second: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
    """
    for item in first:
        if item:
            if second:
                pass
