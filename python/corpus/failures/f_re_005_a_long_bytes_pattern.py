# python-kind: library
"""A sample that breaks PYT-RE-005."""

__all__ = ["PATTERN"]

import re

PATTERN = re.compile(rb"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
