# python-kind: library
"""Read the time with a zone."""

__all__ = ["now"]

from datetime import UTC, datetime


def now() -> datetime:
    """Give the time now.

    Returns:
        The time, in UTC.
    """
    return datetime.now(UTC)
