# python-kind: library
"""Compare with None by identity."""

__all__ = ["first_or_none", "has_value"]

def first_or_none(items: list[str]) -> str | None:
    """Give the first item.

    Args:
        items: The items.

    Returns:
        The first item, or None.
    """
    return items[0] if items else None


def has_value(value: str | None) -> bool:
    """Say whether a value is set.

    Args:
        value: The value.

    Returns:
        True when it is not None.
    """
    return value is not None
