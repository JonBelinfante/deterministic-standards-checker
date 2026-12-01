# python-kind: library
"""A sample that breaks PYT-IO-001."""

__all__ = ["func"]

def func(first: object, second: object, name: object, path: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.
    """
    path.write_text(first)
