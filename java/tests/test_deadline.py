# python-kind: test
"""The five-second limit (C-4), with a clock the test controls."""

import unittest
from unittest import mock

from javacheck import deadline

SECOND = 1_000_000_000


class _Clock:
    """A clock that the test sets.

    Attributes:
        now: The time it shows, in nanoseconds.
    """

    def __init__(self) -> None:
        self.now = 1000

    def __call__(self) -> int:
        return self.now


class TheDeadline(unittest.TestCase):
    def test_the_limit_is_five_seconds_in_nanoseconds(self):
        self.assertEqual(deadline.LIMIT_NANOSECONDS, 5 * SECOND)
        self.assertIsInstance(deadline.LIMIT_NANOSECONDS, int)

    def test_nothing_has_passed(self):
        clock = _Clock()
        deadline.Deadline(clock).check("a.py")

    def test_exactly_five_seconds_passes(self):
        clock = _Clock()
        limit = deadline.Deadline(clock)
        clock.now += 5 * SECOND
        limit.check("a.py")

    def test_one_nanosecond_over_does_not(self):
        clock = _Clock()
        limit = deadline.Deadline(clock)
        clock.now += 5 * SECOND + 1
        with self.assertRaises(deadline.TimeLimitError) as caught:
            limit.check("a.py")
        self.assertEqual(
            str(caught.exception),
            "the time limit of 5 seconds was reached at a.py",
        )

    def test_a_limit_of_its_own(self):
        clock = _Clock()
        limit = deadline.Deadline(clock, 10)
        clock.now += 10
        limit.check("x")
        clock.now += 1
        with self.assertRaises(deadline.TimeLimitError):
            limit.check("x")

    def test_the_clock_is_read_when_it_starts(self):
        clock = _Clock()
        clock.now = 7 * SECOND
        limit = deadline.Deadline(clock)
        clock.now += 4 * SECOND
        limit.check("a.py")


class TheFactory(unittest.TestCase):
    def test_each_file_gets_a_new_deadline(self):
        clock = _Clock()
        make = deadline.factory(clock)
        first = make()
        clock.now += 6 * SECOND
        second = make()
        second.check("b.py")
        with self.assertRaises(deadline.TimeLimitError):
            first.check("a.py")

    def test_the_default_clock_is_the_monotonic_clock(self):
        with mock.patch("time.monotonic_ns", return_value=5) as clock:
            made = deadline.factory()()
            made.check("a.py")
        self.assertGreaterEqual(clock.call_count, 2)
