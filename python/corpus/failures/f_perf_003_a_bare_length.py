# python-kind: library
"""A sample that breaks PYT-PERF-003."""

__all__ = ["func"]

def func(items: object) -> None:
    """Do the sample.

    Args:
        items: The items.
    """
    if len(items):
        pass
