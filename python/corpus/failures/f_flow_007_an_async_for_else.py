# python-kind: library
"""A sample that breaks PYT-FLOW-007."""

__all__ = ["func"]

async def func(items: object) -> None:
    """Do the sample.

    Args:
        items: The items.
    """
    async for item in items:
        pass
    else:
        pass
