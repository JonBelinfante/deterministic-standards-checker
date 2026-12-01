# python-kind: library
"""A sample that breaks PYT-CLS-006."""

__all__ = ["Holder"]

class Holder:
    """Do the sample."""
    def get_first_name(self) -> object:
        """Do the sample.

        Returns:
            The result.
        """
        return self._first_name
