"""The one thing the Bash checker needs from the coverage run: the time limit of a file is raised while the suite is traced.

A trace makes the checker many times slower, so the five-second limit (Bash decision 015) would be tripped by tests that pass
without one. The tests of the limit itself (tests/test_limits.py) pass without a trace and are run again without it if they fail
under one. covtrace enters this once tracing has begun, so the lines that importing `bashcheck.deadline` runs are counted.
"""
import contextlib

TRACED_LIMIT_SECONDS = 120


@contextlib.contextmanager
def raised_limit():
    from bashcheck.deadline import Deadline
    saved = Deadline.__init__.__defaults__
    Deadline.__init__.__defaults__ = (TRACED_LIMIT_SECONDS, None)
    try:
        yield
    finally:
        Deadline.__init__.__defaults__ = saved
