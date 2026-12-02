# python-kind: test
"""The per-file time limit (P2-7, P2-12; design 8a).

A controlled clock is used, so the tests never depend on real time.
"""

from __future__ import annotations

import unittest

from composecheck.deadline import LIMIT_NANOSECONDS, Deadline, deadline_factory
from composecheck.exits import DidNotRunError
from composecheck.orchestrator import Orchestrator
from composecheck.rules.base import Outcome
from composecheck.sources import SourceFile
from tests.fakes import Advances, FakeClock, catalogue, entry


class TheTimeLimit(unittest.TestCase):
    def test_the_limit_is_five_seconds_in_whole_nanoseconds(self):
        self.assertEqual(LIMIT_NANOSECONDS, 5_000_000_000)

    def test_exactly_at_the_limit_is_allowed_and_one_past_it_is_not(self):
        clock = FakeClock(0)
        deadline = Deadline(clock)
        clock.now = LIMIT_NANOSECONDS
        deadline.check("a.yaml")
        clock.now = LIMIT_NANOSECONDS + 1
        with self.assertRaises(DidNotRunError) as caught:
            deadline.check("a.yaml")
        self.assertIn("5 seconds", caught.exception.reason)

    def test_each_file_starts_its_own_deadline(self):
        clock = FakeClock(0)
        factory = deadline_factory(clock)
        clock.now = 4 * 10**9
        first = factory()  # starts at 4 s
        clock.now = 9 * 10**9
        second = factory()  # starts at 9 s
        first.check("a.yaml")  # 5 s into the first file: still allowed
        clock.now = 9 * 10**9 + 1
        second.check("b.yaml")  # 1 ns into the second file
        with self.assertRaises(DidNotRunError):
            first.check("a.yaml")  # 5 s + 1 ns into the first file

    def test_a_slow_rule_stops_the_run_with_exit_three(self):
        clock = FakeClock(0)
        slow = Advances("CMP-TEST-001", clock, LIMIT_NANOSECONDS + 1)
        cat = catalogue(entry("CMP-TEST-001"))
        orchestrator = Orchestrator(cat, [slow], deadline_factory(clock))
        with self.assertRaises(DidNotRunError) as caught:
            orchestrator.check([SourceFile("a.yaml", b"", None)])
        self.assertIn("a.yaml", caught.exception.reason)

    def test_a_fast_rule_does_not_reach_the_limit(self):
        clock = FakeClock(0)
        fast = Advances("CMP-TEST-001", clock, 1)
        orchestrator = Orchestrator(
            catalogue(entry("CMP-TEST-001")), [fast], deadline_factory(clock)
        )
        results = orchestrator.check([SourceFile("a.yaml", b"", None)])
        self.assertEqual(results[0].applied, ["CMP-TEST-001"])
