# python-kind: library
"""A sample that breaks PYT-ERR-006."""

__all__ = ["func"]

def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    try:
        try:
            print(first)
            print(first)
            print(first)
            print(first)
            print(first)
            print(first)
        finally:
            print(first)
    finally:
        print(first)
