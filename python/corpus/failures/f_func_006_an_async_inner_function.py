# python-kind: library
"""A sample that breaks PYT-FUNC-006."""

__all__ = ["outer"]

def outer() -> object:
    """Do the sample.

    Returns:
        The result.
    """
    async def inner() -> object:
        """Do the sample.

        Returns:
            The result.
        """
        return 1

    return inner
