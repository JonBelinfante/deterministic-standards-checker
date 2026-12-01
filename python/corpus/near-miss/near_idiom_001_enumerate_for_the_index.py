# python-kind: library
"""Loop with an index."""

__all__ = ["number"]

def number(items: list[str]) -> list[str]:
    """Number the items.

    Args:
        items: The items.

    Returns:
        Each item with its place.
    """
    return [f"{index} {item}" for index, item in enumerate(items, 1)]
