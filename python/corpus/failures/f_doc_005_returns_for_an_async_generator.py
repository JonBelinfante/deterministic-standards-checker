# python-kind: library
"""A sample that breaks PYT-DOC-005."""

__all__ = ["func"]

async def func() -> object:
    """Do a thing.

    Returns:
        The values.
    """
    yield 1
