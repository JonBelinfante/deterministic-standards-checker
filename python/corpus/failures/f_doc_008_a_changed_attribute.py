# python-kind: library
"""A sample that breaks PYT-DOC-008."""

__all__ = ["Holder"]

class Holder:
    """Hold a thing."""

    def __init__(self) -> None:
        """Start."""
        self.count += 1
