# python-kind: library
"""Numbers that need no name."""

__all__ = ["middle"]

def middle(items: list[int]) -> int:
    """Give the middle item.

    Args:
        items: The items.

    Returns:
        The middle item.
    """
    return items[len(items) // 2 - 1] + 1 - 1
