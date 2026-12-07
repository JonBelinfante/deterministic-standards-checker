# python-kind: library
"""A sample that breaks PYT-RE-006."""

__all__ = ["PATTERN", "VALUE"]

import re

PATTERN = r"(a+)+"
VALUE = re.compile(PATTERN)
