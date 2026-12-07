# python-kind: library
"""A sample that breaks PYT-TYPE-006."""

__all__ = ["Later", "func"]

def func(first: "Later | Missing") -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    pass


class Later:
    """Do the sample."""
    pass
