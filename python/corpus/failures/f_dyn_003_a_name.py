# python-kind: library
"""A sample that breaks PYT-DYN-003."""

__all__ = ["func"]

def func(first: object, second: object, name: object, path: object) -> object:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.

    Returns:
        The result.
    """
    return getattr(first, name)
