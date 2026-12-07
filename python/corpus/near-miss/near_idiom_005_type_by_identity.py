# python-kind: library
"""Compare a type by identity."""

__all__ = ["is_exactly_int"]

def is_exactly_int(value: object) -> bool:
    """Say whether a value is an int and not a subclass.

    Args:
        value: The value.

    Returns:
        True for an exact int.
    """
    return type(value) is int
