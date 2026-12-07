# python-kind: test
"""The orchestrator (PRD F2, AC9; design 4.6 and 4.7).

Order, applicability, the target guard, the catalogue join, sorting and
faults. It is tested with fake rules and a fake catalogue, so it does
not depend on any real rule (P2-8).
"""
import unittest

from dockerfilecheck.deadline import Deadline
from dockerfilecheck.exits import DidNotRunError
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.base import Outcome
from dockerfilecheck.sources import SourceFile, parsed
from tests.fakes import (
    Advances,
    FakeClock,
    Fixed,
    Raises,
    catalogue,
    entry,
    finding,
)


def _source(path, text=b"FROM a\n"):
    tree, error = parsed(text)
    return SourceFile(path, text, tree, error)


def _no_clock_deadline():
    return lambda: Deadline(lambda: 0)


class TheOrchestrator(unittest.TestCase):
    def setUp(self):
        self.cat = catalogue(
            entry("DKF-TEST-001", stage=2), entry("DKF-TEST-002", stage=1)
        )

    def test_runs_every_rule_in_id_order_on_every_file(self):
        first = Fixed("DKF-TEST-001", Outcome(True))
        second = Fixed("DKF-TEST-002", Outcome(True))
        results = Orchestrator(
            self.cat, [second, first], _no_clock_deadline()
        ).check([_source("a.Dockerfile")])
        self.assertEqual(results[0].applied, ["DKF-TEST-001", "DKF-TEST-002"])
        self.assertEqual(first.calls, ["a.Dockerfile"])
        self.assertEqual(second.calls, ["a.Dockerfile"])

    def test_not_applicable_is_recorded_and_cannot_fail_the_file(self):
        rule = Fixed("DKF-TEST-001", Outcome())
        result = Orchestrator(self.cat, [rule], _no_clock_deadline()).check(
            [_source("a.Dockerfile")]
        )[0]
        self.assertEqual(result.not_applicable, ["DKF-TEST-001"])
        self.assertEqual(result.applied, [])
        self.assertTrue(result.conforms)

    def test_a_finding_is_joined_to_the_catalogue_reason_and_fix(self):
        rule = Fixed(
            "DKF-TEST-001",
            Outcome(True, [finding(3, 5, "the value is wrong")]),
        )
        result = Orchestrator(self.cat, [rule], _no_clock_deadline()).check(
            [_source("a.Dockerfile")]
        )[0]
        [report] = result.reports
        self.assertEqual(report.rule, "DKF-TEST-001")
        self.assertEqual((report.line, report.column), (3, 5))
        self.assertEqual(report.detail, "the value is wrong")
        self.assertEqual(report.reason, "Why DKF-TEST-001.")
        self.assertEqual(report.fix, "Fix DKF-TEST-001.")
        self.assertEqual(report.principles, ("P1",))
        self.assertFalse(result.conforms)

    def test_findings_are_sorted_by_stage_then_line_column_and_id(self):
        late = Fixed(
            "DKF-TEST-001", Outcome(True, [finding(1, 1, "stage two")])
        )
        early = Fixed(
            "DKF-TEST-002",
            Outcome(
                True,
                [finding(9, 1, "stage one"), finding(2, 4, "stage one too")],
            ),
        )
        result = Orchestrator(
            self.cat, [late, early], _no_clock_deadline()
        ).check([_source("a.Dockerfile")])[0]
        self.assertEqual(
            [
                (result_item.stage, result_item.line)
                for result_item in result.reports
            ],
            [(1, 2), (1, 9), (2, 1)],
        )

    def test_files_are_checked_in_byte_order_of_path(self):
        rule = Fixed("DKF-TEST-001", Outcome(True))
        sources = [
            _source("b.Dockerfile"),
            _source("B.Dockerfile"),
            _source("a.Dockerfile"),
        ]
        results = Orchestrator(self.cat, [rule], _no_clock_deadline()).check(
            sources
        )
        self.assertEqual(
            [result.path for result in results],
            ["B.Dockerfile", "a.Dockerfile", "b.Dockerfile"],
        )

    def test_a_rule_that_raises_stops_the_run_with_did_not_run(self):
        orchestrator = Orchestrator(
            self.cat, [Raises("DKF-TEST-001")], _no_clock_deadline()
        )
        with self.assertRaises(DidNotRunError) as caught:
            orchestrator.check([_source("a.Dockerfile")])
        self.assertIn("DKF-TEST-001", caught.exception.reason)
        self.assertIn("ValueError", caught.exception.reason)

    def test_a_rule_that_returns_no_outcome_stops_the_run(self):
        class Wrong(Fixed):
            def check_source(self, source):
                return "not an outcome"

        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat, [Wrong("DKF-TEST-001", None)], _no_clock_deadline()
            ).check([_source("a.Dockerfile")])

    def test_a_did_not_run_from_a_rule_is_passed_on_unchanged(self):
        class Stops(Fixed):
            def check_source(self, source):
                raise DidNotRunError("the rule says why")

        with self.assertRaises(DidNotRunError) as caught:
            Orchestrator(
                self.cat, [Stops("DKF-TEST-001", None)], _no_clock_deadline()
            ).check([_source("a.Dockerfile")])
        self.assertEqual(caught.exception.reason, "the rule says why")

    def test_a_rule_not_in_the_catalogue_is_refused_before_anything_runs(self):
        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat,
                [Fixed("DKF-TEST-999", Outcome(True))],
                _no_clock_deadline(),
            )

    def test_a_rule_registered_twice_is_refused(self):
        rule = Fixed("DKF-TEST-001", Outcome(True))
        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat,
                [rule, Fixed("DKF-TEST-001", Outcome(True))],
                _no_clock_deadline(),
            )

    def test_not_applicable_with_findings_is_an_internal_fault(self):
        rule = Fixed("DKF-TEST-001", Outcome(False, [finding(1, 1, "x")]))
        with self.assertRaises(DidNotRunError):
            Orchestrator(self.cat, [rule], _no_clock_deadline()).check(
                [_source("a.Dockerfile")]
            )

    def test_the_time_limit_is_checked_for_each_file(self):
        clock = FakeClock()
        rule = Advances("DKF-TEST-001", clock, 6_000_000_000)
        with self.assertRaises(DidNotRunError) as caught:
            Orchestrator(self.cat, [rule], lambda: Deadline(clock)).check(
                [_source("a.Dockerfile")]
            )
        self.assertIn("a.Dockerfile", caught.exception.reason)


class TheTargetGuard(unittest.TestCase):
    """A linux rule is not applicable to a Windows file.

    A rule marked linux is not applicable to a Windows file; nothing is
    skipped silently (decision 006).
    """

    WINDOWS = b"FROM mcr.microsoft.com/windows/servercore:ltsc2022\n"

    def setUp(self):
        self.cat = catalogue(
            entry("DKF-TEST-001", targets="linux"),
            entry("DKF-TEST-002", targets="any"),
        )
        self.linux_rule = Fixed(
            "DKF-TEST-001", Outcome(True, [finding(1, 1, "x")])
        )
        self.any_rule = Fixed("DKF-TEST-002", Outcome(True))

    def run_on(self, text):
        return Orchestrator(
            self.cat, [self.linux_rule, self.any_rule], _no_clock_deadline()
        ).check([_source("a", text)])[0]

    def test_a_linux_file_gets_every_rule(self):
        result = self.run_on(b"FROM python:3.12\n")
        self.assertEqual(
            (result.target, result.applied),
            ("linux", ["DKF-TEST-001", "DKF-TEST-002"]),
        )

    def test_a_windows_file_does_not_run_a_linux_rule(self):
        result = self.run_on(self.WINDOWS)
        self.assertEqual(result.target, "windows")
        self.assertEqual(
            (result.applied, result.not_applicable),
            (["DKF-TEST-002"], ["DKF-TEST-001"]),
        )
        self.assertEqual(self.linux_rule.calls, [])
        self.assertTrue(result.conforms)

    def test_a_file_that_does_not_parse_is_judged_as_linux(self):
        result = self.run_on(b"RUM x\n")
        self.assertEqual(
            (result.target, result.applied),
            ("linux", ["DKF-TEST-001", "DKF-TEST-002"]),
        )
