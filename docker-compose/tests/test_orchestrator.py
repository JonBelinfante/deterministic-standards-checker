# python-kind: test
"""The orchestrator (PRD F2, AC9; design 4.6 and 4.7).

It covers order, applicability, the catalogue join, sorting, and faults.
It is tested with fake rules and a fake catalogue, so it does not depend
on any real rule (P2-8, P2-14).
"""

from __future__ import annotations

import unittest

from composecheck.deadline import Deadline
from composecheck.exits import DidNotRunError
from composecheck.orchestrator import Orchestrator
from composecheck.rules.base import Outcome
from composecheck.sources import SourceFile
from tests.fakes import Fixed, Raises, catalogue, entry, finding


def _source(path, raw=b""):
    return SourceFile(path, raw, None)


def _no_clock_deadline():
    return lambda: Deadline(lambda: 0)


class TheOrchestrator(unittest.TestCase):
    def setUp(self):
        self.cat = catalogue(
            entry("CMP-TEST-001", stage=2), entry("CMP-TEST-002", stage=1)
        )

    def test_runs_every_rule_in_id_order_on_every_file(self):
        first = Fixed("CMP-TEST-001", Outcome(True))
        second = Fixed("CMP-TEST-002", Outcome(True))
        results = Orchestrator(
            self.cat, [second, first], _no_clock_deadline()
        ).check([_source("a.yaml")])
        self.assertEqual(results[0].applied, ["CMP-TEST-001", "CMP-TEST-002"])
        self.assertEqual(first.calls, ["a.yaml"])
        self.assertEqual(second.calls, ["a.yaml"])

    def test_not_applicable_is_recorded_and_cannot_fail_the_file(self):
        rule = Fixed("CMP-TEST-001", Outcome())
        result = Orchestrator(
            self.cat, [rule], _no_clock_deadline()
        ).check([_source("a.yaml")])[0]
        self.assertEqual(result.not_applicable, ["CMP-TEST-001"])
        self.assertEqual(result.applied, [])
        self.assertTrue(result.conforms)

    def test_a_finding_is_joined_to_the_catalogue_reason_and_fix(self):
        rule = Fixed(
            "CMP-TEST-001",
            Outcome(True, [finding(3, 5, "the value is wrong")])
        )
        result = Orchestrator(
            self.cat, [rule], _no_clock_deadline()
        ).check([_source("a.yaml")])[0]
        [report] = result.reports
        self.assertEqual(report.rule, "CMP-TEST-001")
        self.assertEqual((report.line, report.column), (3, 5))
        self.assertEqual(report.detail, "the value is wrong")
        self.assertEqual(report.reason, "Why CMP-TEST-001.")
        self.assertEqual(report.fix, "Fix CMP-TEST-001.")
        self.assertEqual(report.principles, ("P1",))
        self.assertFalse(result.conforms)

    def test_findings_are_sorted_by_stage_then_line_column_and_id(self):
        # stage 2 in the catalogue
        late = Fixed(
            "CMP-TEST-001", Outcome(True, [finding(1, 1, "stage two")])
        )
        early = Fixed(
            "CMP-TEST-002",
            Outcome(
                True,
                [finding(9, 1, "stage one"), finding(2, 4, "stage one too")]
            )
        )
        result = Orchestrator(
            self.cat, [late, early], _no_clock_deadline()
        ).check([_source("a.yaml")])[0]
        self.assertEqual(
            [(report.stage, report.line) for report in result.reports],
            [(1, 2), (1, 9), (2, 1)]
        )

    def test_files_are_checked_in_byte_order_of_path(self):
        rule = Fixed("CMP-TEST-001", Outcome(True))
        sources = [_source("b.yaml"), _source("B.yaml"), _source("a.yaml")]
        results = Orchestrator(
            self.cat, [rule], _no_clock_deadline()
        ).check(sources)
        self.assertEqual(
            [report.path for report in results], ["B.yaml", "a.yaml", "b.yaml"]
        )

    def test_a_rule_that_raises_stops_the_run_with_did_not_run(self):
        orchestrator = Orchestrator(
            self.cat, [Raises("CMP-TEST-001")], _no_clock_deadline()
        )
        with self.assertRaises(DidNotRunError) as caught:
            orchestrator.check([_source("a.yaml")])
        self.assertIn("CMP-TEST-001", caught.exception.reason)
        self.assertIn("ValueError", caught.exception.reason)

    def test_a_rule_that_returns_no_outcome_stops_the_run(self):
        class Wrong(Fixed):
            def check(self, source):
                return "not an outcome"

        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat, [Wrong("CMP-TEST-001", None)], _no_clock_deadline()
            ).check([_source("a.yaml")])

    def test_a_rule_not_in_the_catalogue_is_refused_before_anything_runs(self):
        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat,
                [Fixed("CMP-TEST-999", Outcome(True))],
                _no_clock_deadline()
            )

    def test_a_rule_registered_twice_is_refused(self):
        rule = Fixed("CMP-TEST-001", Outcome(True))
        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat,
                [rule, Fixed("CMP-TEST-001", Outcome(True))],
                _no_clock_deadline()
            )

    def test_not_applicable_with_findings_is_an_internal_fault(self):
        rule = Fixed("CMP-TEST-001", Outcome(False, [finding(1, 1, "x")]))
        with self.assertRaises(DidNotRunError):
            Orchestrator(
                self.cat, [rule], _no_clock_deadline()
            ).check([_source("a.yaml")])
