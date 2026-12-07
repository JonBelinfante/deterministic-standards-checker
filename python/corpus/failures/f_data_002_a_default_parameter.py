# python-kind: library
"""A sample that breaks PYT-DATA-002."""

__all__ = ["Holder"]

class Holder:
    """Do the sample."""
    def __init__(self, left: object, right: object=1) -> None:
        self.left = left
        self.right = right
