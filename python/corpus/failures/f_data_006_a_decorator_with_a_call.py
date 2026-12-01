# python-kind: library
"""A sample that breaks PYT-DATA-006."""

__all__ = ["Holder"]

from dataclasses import dataclass


@dataclass(frozen=True)
class Holder:
    """Do the sample."""
    items: list[int] = []
