# python-kind: library
"""The time limit: checking one file may take at most five seconds
(decision 015).

This is the only module that reads a clock. A run that goes over the
limit ends with an internal error (exit 3) and gives no verdict, so a
timeout never turns into a pass or a fail and no verdict can differ from
machine to machine. The check is cooperative: the parser asks between
tokens and the orchestrator between rules, so a run may overrun by the
length of one step.
"""
from __future__ import annotations

__all__ = ["Deadline", "LIMIT_SECONDS", "TimeLimitExceeded"]

import time
from typing import Any, Callable

LIMIT_SECONDS = 5


class TimeLimitExceeded(Exception):
    """One file took longer than the limit."""


class Deadline:
    def __init__(
        self,
        seconds: int = LIMIT_SECONDS,
        clock: Callable[[], Any] | None = None,
    ) -> None:
        self.seconds = seconds
        self.clock = (
            clock if clock is not None else time.monotonic
        )  # looked up now, so a test can replace it
        self.started = self.clock()

    def check(self) -> None:
        if self.clock() - self.started > self.seconds:
            raise TimeLimitExceeded(f"took longer than {self.seconds} seconds")
