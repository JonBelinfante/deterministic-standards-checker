# python-kind: library
"""A sample that breaks PYT-SCOPE-007."""

__all__ = ["func"]

def func(items: object) -> None:
    """Do the sample.

    Args:
        items: The items.
    """
    for first, second in items:
        first = 1
        print(first, second)
