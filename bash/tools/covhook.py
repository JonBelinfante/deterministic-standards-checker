# python-kind: library
"""Raise the time limit of a file while the suite is traced.

This is the one thing the Bash checker needs from the coverage run. A
trace makes the checker many times slower, so the five-second limit
(Bash decision 015) would be tripped by tests that pass without one.
The tests of the limit itself (tests/test_limits.py) pass without a
trace and are run again without it if they fail under one. covtrace
enters this once tracing has begun, so the lines that importing
`bashcheck.deadline` runs are counted.

The limit is raised with a scoped `mock.patch.object`, not by assigning
to `Deadline.__init__.__defaults__`. The standard forbids assigning to
an attribute of an imported name (DYN-004). The patch is the same
change, held for one block and undone when it ends; Jon accepted it as
the form this hook takes, on 2 December 2026.
"""

from __future__ import annotations

__all__ = ["TRACED_LIMIT_SECONDS", "raised_limit"]

import contextlib
from typing import Callable, Iterator
from unittest import mock

from bashcheck.deadline import Deadline

TRACED_LIMIT_SECONDS = 120
START = Deadline.__init__


def start_with_raised_limit(
    deadline: Deadline,
    seconds: int = TRACED_LIMIT_SECONDS,
    clock: Callable[[], float] | None = None,
) -> None:
    """Start a deadline with the raised limit as its default.

    Args:
        deadline: The deadline to start.
        seconds: The limit, in seconds.
        clock: The clock, or None for the default.
    """
    START(deadline, seconds, clock)


@contextlib.contextmanager
def raised_limit() -> Iterator[None]:
    """Raise the time limit of a file, and put it back afterwards.

    Yields:
        Nothing. The limit is raised while the block runs.
    """
    with mock.patch.object(Deadline, "__init__",
                           start_with_raised_limit):
        yield
