# python-kind: library
"""A sample that breaks PYT-CLS-008."""

__all__ = ["Holder"]

class Holder:
    """Do the sample."""
    def __del__(self) -> None:
        pass
