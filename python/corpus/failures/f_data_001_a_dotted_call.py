# python-kind: library
"""A sample that breaks PYT-DATA-001."""

__all__ = ["Point"]

import collections

Point = collections.namedtuple("Point", "left right")
