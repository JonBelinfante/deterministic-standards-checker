# python-kind: library
"""The time limit for one file: 5 seconds.

See design section 8a and Bash decision 015. This is the only module
that reads the clock. Reaching the limit gives exit 3 and no verdict. It
never changes a result. The limit is kept in whole nanoseconds, so no
float is used.
"""

from __future__ import annotations

__all__ = ["Deadline", "LIMIT_NANOSECONDS", "deadline_factory"]

from collections.abc import Callable
import time

from dockerfilecheck.exits import DidNotRunError

LIMIT_NANOSECONDS = 5 * 1_000_000_000


class Deadline:
    """A limit that starts when it is made.

    Attributes:
        clock: The function that gives the time in nanoseconds.
        limit: The limit in nanoseconds.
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
        self.clock = clock
        self.limit = limit
        self.start = clock()

    def check(self, where: str) -> None:
        """Raise once more than the limit has passed.

        Args:
            where: The file, for the message.

        Raises:
            DidNotRunError: More than the limit has passed.
        """
        if self.clock() - self.start > self.limit:
            raise DidNotRunError(
                f"the time limit of 5 seconds was reached at {where}"
            )


def deadline_factory(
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
