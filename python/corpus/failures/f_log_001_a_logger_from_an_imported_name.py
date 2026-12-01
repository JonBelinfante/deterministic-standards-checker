# python-kind: library
"""A sample that breaks PYT-LOG-001."""

__all__ = ["func", "logger"]

from logging import getLogger

logger = getLogger(__name__)


def func(first: object) -> None:
    """Do the sample.

    Args:
        first: The first.
    """
    logger.info("x")
