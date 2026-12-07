# python-kind: library
"""Work out how long to wait between attempts."""

__all__ = ["delays"]

from collections.abc import Iterator

FIRST_DELAY = 1.0
GROWTH = 2.0


def delays(attempts: int, *, ceiling: float = 30.0) -> Iterator[float]:
    """Give the wait before each retry.

    Args:
        attempts: How many retries to plan.
        ceiling: The longest wait.

    Yields:
        The seconds to wait, doubling each time up to the ceiling.
    """
    wait = FIRST_DELAY
    for _ in range(attempts):
        yield min(wait, ceiling)
        wait *= GROWTH
