# python-kind: library
"""A sample that breaks PYT-NAME-008."""

__all__ = ["A"]

class A:
    """Do the sample."""
    def __class_getitem__(self, item: object) -> None:
        pass
