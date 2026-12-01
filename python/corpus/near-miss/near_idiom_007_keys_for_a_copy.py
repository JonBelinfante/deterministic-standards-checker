# python-kind: library
"""Copy the keys of a table."""

__all__ = ["names"]

def names(table: dict[str, int]) -> list[str]:
    """List the keys of a table.

    Args:
        table: The table.

    Returns:
        The keys, in order.
    """
    return list(table.keys())
