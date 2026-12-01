# python-kind: library
"""A sample that breaks PYT-FLOW-013."""

__all__ = ["func"]

async def func(first: object, second: object) -> None:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
    """
    with first:
        async with second:
            pass
