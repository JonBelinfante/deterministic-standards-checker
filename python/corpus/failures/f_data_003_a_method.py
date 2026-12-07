# python-kind: library
"""A sample that breaks PYT-DATA-003."""

__all__ = ["Holder"]

class Holder:
    """Do the sample."""
    def method(self) -> object:
        """Do the sample.

        Returns:
            The result.
        """
        return 1, 2, 3, 4
