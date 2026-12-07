# python-kind: library
"""A sample that breaks PYT-CLS-002."""

__all__ = ["A", "B", "C", "make"]

class A:
    """Do the sample."""
    pass


class B(A):
    """Do the sample."""
    pass


class C(B):
    """Do the sample."""
    pass


def make() -> None:
    """Do the sample."""
    class D(C):
        """Do the sample."""
        pass
