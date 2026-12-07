# python-kind: library
"""The time limit for one file: 5 seconds (Bash decision 015).

This is the only module that reads the clock. Reaching the limit stops
the run with exit 3 and gives no verdict. It never changes a result. The
limit is kept in whole nanoseconds, so no float is used.
"""

__all__ = ["Deadline", "LIMIT_NANOSECONDS", "TimeLimitError", "factory"]

from collections.abc import Callable
import time

LIMIT_NANOSECONDS = 5 * 1_000_000_000


class TimeLimitError(Exception):
    """A file took more than the limit.

    The message says where.
    """


class Deadline:
    """A limit that starts when it is made.

    Attributes:
        limit: The limit in nanoseconds.
        clock: The function that gives the time in nanoseconds.
        start: The time when the limit began.
    """

    def __init__(
        self, clock: Callable[[], int], limit: int = LIMIT_NANOSECONDS
    ) -> None:
        """Start the clock.

        Args:
            clock: A function that gives the time in nanoseconds.
            limit: The most time, in nanoseconds, that may pass.
        """
        self.limit = limit
        self.clock = clock
        self.start = clock()

    def check(self, where: str) -> None:
        """Raise `TimeLimitError` once more than the limit has passed.

        Args:
            where: What was being done, for the message.

        Raises:
            TimeLimitError: More than the limit has passed. Exactly the
                limit has not.
        """
        if self.clock() - self.start > self.limit:
            raise TimeLimitError(f"the time limit of 5 seconds was reached "
                            f"at {where}")


def factory(
    clock: Callable[[], int] | None = None,
) -> Callable[[], Deadline]:
    """Make a function that starts a new deadline for each file.

    Args:
        clock: A function that gives the time in nanoseconds. By default
            it is the monotonic clock of the system.

    Returns:
        The function.
    """
    read = clock if clock is not None else time.monotonic_ns
    return lambda: Deadline(read)
