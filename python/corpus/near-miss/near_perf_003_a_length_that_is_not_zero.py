# python-kind: library
"""Compare a length with another number."""

__all__ = ["is_pair"]

def is_pair(items: list[str]) -> bool:
    """Say whether there are two items.

    Args:
        items: The items.

    Returns:
        True for two items.
    """
    return len(items) == 2
