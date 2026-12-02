# python-kind: test
"""Exit codes (P2-6) and the per-file time limit (P2-4).

See PRD section 11 and design 8a: exactly 5 seconds passes, just over
does not.
"""
import unittest

from dockerfilecheck.deadline import LIMIT_NANOSECONDS, Deadline, deadline_factory
from dockerfilecheck.exits import (
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
    DidNotRunError,
    InputError,
)
from tests.fakes import FakeClock


class TheExits(unittest.TestCase):
    def test_the_codes(self):
        self.assertEqual(
            (
                EXIT_CONFORMS,
                EXIT_DOES_NOT_CONFORM,
                EXIT_INPUT_ERROR,
                EXIT_DID_NOT_RUN,
            ),
            (0, 1, 2, 3),
        )

    def test_the_errors(self):
        self.assertEqual(DidNotRunError("why").reason, "why")
        self.assertEqual(str(InputError("bad")), "bad")


class TheDeadline(unittest.TestCase):
    def test_exactly_five_seconds_passes_and_just_over_does_not(self):
        clock = FakeClock()
        deadline = Deadline(clock)
        clock.now = LIMIT_NANOSECONDS
        deadline.check("a.Dockerfile")
        clock.now = LIMIT_NANOSECONDS + 1
        with self.assertRaises(DidNotRunError) as caught:
            deadline.check("a.Dockerfile")
        self.assertIn("a.Dockerfile", caught.exception.reason)

    def test_each_file_starts_a_new_deadline(self):
        clock = FakeClock()
        make = deadline_factory(clock)
        first = make()
        clock.now = LIMIT_NANOSECONDS + 5
        make().check("b")
        with self.assertRaises(DidNotRunError):
            first.check("a")

    def test_the_default_clock_is_the_system_monotonic_clock(self):
        deadline_factory()().check("a")


if __name__ == "__main__":
    unittest.main()
