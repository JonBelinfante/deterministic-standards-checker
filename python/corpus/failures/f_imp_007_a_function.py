# python-kind: library
"""A sample that breaks PYT-IMP-007."""

__all__ = []

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    def func() -> None:
        """Do the sample."""
        pass
