# python-kind: library
"""A sample that breaks PYT-FLOW-003."""

__all__ = ["func"]

async def func(items: object) -> object:
    """Do the sample.

    Args:
        items: The items.

    Returns:
        The result.
    """
    result = []
    async for item in items:
        result.append(item)
    return result
