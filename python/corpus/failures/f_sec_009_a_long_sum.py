# python-kind: library
"""A sample that breaks PYT-SEC-009."""

__all__ = ["func"]

def func(first: object, second: object, name: object, path: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.
    """
    first.execute("DELETE FROM t WHERE " + second + " = 1")
