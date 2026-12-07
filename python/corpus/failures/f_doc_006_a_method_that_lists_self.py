# python-kind: library
"""A sample that breaks PYT-DOC-006."""

__all__ = ["Holder"]

class Holder:
    """Hold a thing."""

    def method(self, first: object) -> None:
        """Do a thing.

        Args:
            self: The object.
            a: One.
        """
