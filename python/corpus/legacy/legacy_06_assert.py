# python-kind: library
"""Divide."""

__all__ = ["divide"]


def divide(a, b):
    """Divide a by b."""
    assert b != 0, "b is zero"
    if type(a) == int and type(b) == int:
        return a / b
    return None
