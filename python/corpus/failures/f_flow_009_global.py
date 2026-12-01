# python-kind: library
"""A sample that breaks PYT-FLOW-009."""

__all__ = ["VALUE", "func"]

VALUE = 1


def func() -> None:
    """Do the sample."""
    global VALUE
    VALUE = 2
