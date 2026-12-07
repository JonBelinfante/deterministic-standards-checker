# python-kind: library
"""A sample that breaks PYT-IDIOM-017."""

__all__ = ["func"]

def func(handle: object) -> object:
    """Do the sample.

    Args:
        handle: The handle.

    Returns:
        The result.
    """
    return [line for line in handle.readlines()]
