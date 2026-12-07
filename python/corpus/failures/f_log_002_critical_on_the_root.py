# python-kind: library
"""A sample that breaks PYT-LOG-002."""

__all__ = ["func"]

import logging


def func() -> None:
    """Do the sample."""
    logging.critical("x")
