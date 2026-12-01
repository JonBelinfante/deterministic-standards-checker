# python-kind: library
"""A sample that breaks PYT-FLOW-015."""

__all__ = ["first", "second", "third"]

first = zip([1], [2])
second = zip([1], [2], strict=True)
third = zip([1], [2])
