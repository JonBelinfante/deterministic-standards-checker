# python-kind: library
"""The time limit: one file may take five seconds (decision 015).

This is the only module that reads a clock. A run that goes over the
limit ends with an internal error (exit 3) and gives no verdict, so a
timeout never turns into a pass or a fail and no verdict can differ from
machine to machine. The check is cooperative: the parser asks between
tokens and the orchestrator between rules, so a run may overrun by the
length of one step.
"""
from __future__ import annotations

__all__ = ["Deadline", "LIMIT_SECONDS", "TimeLimitExceeded"]

from numbers import Real
import time
from typing import Callable

LIMIT_SECONDS = 5


class TimeLimitExceeded(Exception):
    """One file took longer than the limit."""


class Deadline:
    """The time left to check one file.

    Attributes:
        seconds: The time the file may take.
        clock: The function that gives the time in seconds.
        started: The time when the deadline was made.
    """

    def __init__(
        self,
        seconds: int = LIMIT_SECONDS,
        clock: Callable[[], Real] | None = None,
    ) -> None:
        """Start the time limit now.

        Args:
            seconds: The time one file may take.
            clock: A function that gives the time in seconds, or None
                for the monotonic clock.
        """
        self.seconds = seconds
        self.clock = (
            clock if clock is not None else time.monotonic
        )  # looked up now, so a test can replace it
        self.started = self.clock()

    def check(self) -> None:
        """Stop the run if the file has taken too long.

        Raises:
            TimeLimitExceeded: More than the limit has passed.
        """
        if self.clock() - self.started > self.seconds:
            raise TimeLimitExceeded(f"took longer than {self.seconds} seconds")
