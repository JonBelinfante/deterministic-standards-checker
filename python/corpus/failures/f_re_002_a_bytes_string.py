# python-kind: library
"""A sample that breaks PYT-RE-002."""

__all__ = ["PATTERN"]

import re

PATTERN = re.compile(b"x")
