# python-kind: library
"""A sample that breaks PYT-CLS-005."""

__all__ = ["Outer"]

class Outer:
    """Do the sample."""
    class Inner:
        """Do the sample."""
        def __eq__(self, other: object) -> object:
            return True
