# python-kind: library
"""A sample that breaks PYT-DYN-008."""

__all__ = ["First"]

class First:
    """Do the sample."""
    async def __get__(self, obj: object, owner: object) -> None:
        pass
