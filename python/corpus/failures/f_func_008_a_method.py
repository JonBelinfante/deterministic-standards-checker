# python-kind: library
"""A sample that breaks PYT-FUNC-008."""

__all__ = ["Holder"]

class Holder:
    """Do the sample."""
    def method(self, first: object) -> object:
        """Do the sample.

        Args:
            first: The first.

        Returns:
            The result.
        """
        if first:
            return 1
        if first == 2:
            return 2
        if first == 3:
            return 3
        if first == 4:
            return 4
        return 5
