# python-kind: library
"""A sample that breaks PYT-STRUCT-006."""

__all__ = ["first"]

first = 1
__all__ = ["a"]
__all__ += ["b"]
