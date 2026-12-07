# python-kind: library
"""A sample that breaks PYT-FUNC-010."""

__all__ = ["value"]

import functools

value = functools.reduce(max, [1, 2])
