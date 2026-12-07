# python-kind: library
"""A sample that breaks PYT-ERR-007."""

__all__ = ["func"]

def func() -> None:
    """Do the sample."""
    class FirstError(BaseException):
        """Do the sample."""
        pass
