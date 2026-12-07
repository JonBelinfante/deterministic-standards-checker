# python-kind: library
"""A sample that breaks PYT-RE-004."""

__all__ = ["PATTERN"]

import re

PATTERN = re.compile(r"*a")
