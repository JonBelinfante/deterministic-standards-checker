# python-kind: library
"""A default that builds a new list."""

__all__ = ["add"]

def add(item: str, items: list[str] | None = None) -> list[str]:
    """Add an item to a list.

    Args:
        item: The item.
        items: The list, or None for a new one.

    Returns:
        The list with the item.
    """
    found = [] if items is None else items
    found.append(item)
    return found
