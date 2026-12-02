# python-kind: library
"""The per-file time limit: 5 seconds (Compose design section 8a; Bash decision 015).

This is the only module that reads the clock. Reaching the limit gives exit 3 and no verdict; it never changes a
result. The limit is kept in whole nanoseconds, so no float is used.
"""

from __future__ import annotations

import time
from typing import Callable

from composecheck.exits import DidNotRun

LIMIT_NANOSECONDS = 5 * 1_000_000_000


class Deadline:
    def __init__(
        self, clock: Callable[[], int], limit: int = LIMIT_NANOSECONDS
    ) -> None:
        self._clock = clock
        self._limit = limit
        self._start = clock()

    def check(self, where: str) -> None:
        """Raise DidNotRun once more than the limit has passed. `where` names the file, for the message."""
        if self._clock() - self._start > self._limit:
            raise DidNotRun(
                f"the time limit of 5 seconds was reached at {where}"
            )


def deadline_factory(
    clock: Callable[[], int] | None = None
) -> Callable[[], Deadline]:
    """A function that starts a new deadline for each file. The default clock is the system's monotonic clock."""
    read = clock if clock is not None else time.monotonic_ns
    return lambda: Deadline(read)
