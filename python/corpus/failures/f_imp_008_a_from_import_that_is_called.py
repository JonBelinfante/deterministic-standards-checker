# python-kind: library
"""A sample that breaks PYT-IMP-008."""

__all__ = ["value"]

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


value = Path.cwd()
