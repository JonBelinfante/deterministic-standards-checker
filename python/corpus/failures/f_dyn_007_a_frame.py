# python-kind: library
"""A sample that breaks PYT-DYN-007."""

__all__ = ["VALUE"]

import sys

VALUE = sys._getframe()
