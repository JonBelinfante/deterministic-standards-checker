# python-kind: library
"""A sample that breaks PYT-CLS-010."""

__all__ = ["Outer"]

class Outer:
    """Do the sample."""
    class A(B, C):
        """Do the sample."""
        pass
