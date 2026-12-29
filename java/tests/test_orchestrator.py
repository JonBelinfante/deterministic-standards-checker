# python-kind: test
"""Running the rules on the files (C-4), with fake rules."""

import random
import unittest

from javacheck import catalogue, deadline, verdict
from javacheck.exits import DidNotRunError
from javacheck.orchestrator import Orchestrator
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import parse

A_CLASS = "// java-kind: library\nclass A {}\n"


def _entry(number: int, stage: int) -> dict[str, object]:
    return {
        "id": f"JAV-FAKE-{number:03d}",
        "family": "FAKE",
        "stage": stage,
        "principles": ["P1", "P2"],
        "text": f"Text {number}.",
        "why": f"Why {number}.",
        "fix": f"Fix {number}.",
        "profiles": ["A", "L", "T"],
    }


DATA = catalogue.Catalogue(
    {
        "standard": {"name": "Java standard", "version": 1},
        "constitutionVersion": 1,
        "principles": [
            {"id": "P1", "name": "One"},
            {"id": "P2", "name": "Two"},
        ],
        "rules": [
            _entry(1, 3),
            _entry(2, 1),
            _entry(3, 4),
            _entry(4, 4),
            _entry(5, 2),
        ],
    }
)


def _fake(number: int, finds=(), applicable=True, raises=None, result=None):
    class Fake(base.Rule):
        rule_id = f"JAV-FAKE-{number:03d}"

        def check_source(self, source):
            if raises:
                raise raises
            if result is not None:
                return result
            return base.Outcome(
                applicable,
                tuple(
                    base.Finding(line, column, detail)
                    for line, column, detail in finds
                ),
            )

    return Fake()


def _source(path: str = "A.java", text: str = A_CLASS) -> Source:
    data = text.encode("utf-8")
    return Source(path, data, parse.parse(data))


def _five_rules():
    return [
        _fake(1, [(1, 1, "a")]),
        _fake(2, [(1, 1, "b")]),
        _fake(3, [(1, 1, "c")]),
        _fake(4),
        _fake(5),
    ]


class _Clock:
    now = 0

    def __call__(self) -> int:
        return self.now


def _run(rules, sources, clock=None):
    clock = clock or _Clock()
    orchestrator = Orchestrator(DATA, rules, deadline.factory(clock))
    return orchestrator.check(sources)


class TheJoin(unittest.TestCase):
    def test_a_finding_gets_the_text_of_the_catalogue(self):
        (result,) = _run([_fake(1, [(3, 7, "detail")])], [_source()])
        self.assertEqual(
            result.reports,
            (
                verdict.Report(
                    "JAV-FAKE-001",
                    ("P1", "P2"),
                    3,
                    7,
                    "detail",
                    "Why 1.",
                    "Fix 1.",
                ),
            ),
        )

    def test_the_file_carries_its_path_and_profile(self):
        (result,) = _run([_fake(1)], [_source("p/A.java")])
        self.assertEqual(
            (result.path, result.profile), ("p/A.java", "library")
        )
        (result,) = _run([_fake(1)], [_source(text="class A {}\n")])
        self.assertIsNone(result.profile)

    def test_a_rule_that_applies_is_listed_and_one_that_does_not_is_not(self):
        (result,) = _run(
            [_fake(1), _fake(2, applicable=False), _fake(3)], [_source()]
        )
        self.assertEqual(result.applied, ("JAV-FAKE-001", "JAV-FAKE-003"))
        self.assertEqual(result.not_applicable, ("JAV-FAKE-002",))
        self.assertTrue(result.conforms)

    def test_a_file_with_a_finding_does_not_conform(self):
        (result,) = _run([_fake(1, [(1, 1, "d")])], [_source()])
        self.assertFalse(result.conforms)

    def test_no_files_give_no_results(self):
        self.assertEqual(_run([_fake(1)], []), ())

    def test_no_rules_give_a_file_that_conforms(self):
        (result,) = _run([], [_source()])
        self.assertEqual((result.applied, result.reports), ((), ()))


class TheOrder(unittest.TestCase):
    def test_findings_are_ordered_by_stage_line_column_rule_and_detail(self):
        rules = [
            _fake(1, [(1, 1, "stage 3")]),
            _fake(2, [(9, 9, "stage 1, late")]),
            _fake(3, [(2, 5, "b"), (2, 5, "a"), (2, 1, "first column")]),
            _fake(4, [(2, 5, "same place, later rule")]),
            _fake(5, [(5, 1, "stage 2")]),
        ]
        (result,) = _run(rules, [_source()])
        self.assertEqual(
            [(raw.rule[-3:], raw.detail) for raw in result.reports],
            [
                ("002", "stage 1, late"),
                ("005", "stage 2"),
                ("001", "stage 3"),
                ("003", "first column"),
                ("003", "a"),
                ("003", "b"),
                ("004", "same place, later rule"),
            ],
        )

    def test_the_order_of_the_rules_does_not_change_the_result(self):
        expected = _run(_five_rules(), [_source()])
        for seed in range(5):
            shuffled = _five_rules()
            random.Random(seed).shuffle(shuffled)
            self.assertEqual(_run(shuffled, [_source()]), expected)

    def test_files_are_in_byte_order_of_their_paths(self):
        found = _run(
            [_fake(1)],
            [
                _source("b.java"),
                _source("B.java"),
                _source("é.java"),
                _source("a.java"),
            ],
        )
        self.assertEqual(
            [raw.path for raw in found],
            ["B.java", "a.java", "b.java", "é.java"],
        )

    def test_the_order_of_the_files_does_not_change_the_result(self):
        files = [_source("a.java"), _source("b.java"), _source("c.java")]
        self.assertEqual(
            _run([_fake(1)], files), _run([_fake(1)], files[::-1])
        )


class TheFaults(unittest.TestCase):
    def _refused(self, rules, files=None, clock=None) -> str:
        with self.assertRaises(DidNotRunError) as caught:
            _run(rules, files or [_source()], clock)
        return caught.exception.reason

    def test_a_rule_that_raises_stops_the_run(self):
        reason = self._refused([_fake(1, raises=KeyError("secret value"))])
        self.assertEqual(
            reason, "rule JAV-FAKE-001 failed on A.java (KeyError)"
        )

    def test_what_a_rule_raised_is_never_printed(self):
        reason = self._refused(
            [_fake(1, raises=ValueError("password=hunter2"))]
        )
        self.assertNotIn("hunter2", reason)

    def test_a_deep_recursion_in_a_rule_stops_the_run(self):
        reason = self._refused([_fake(1, raises=RecursionError("x"))])
        self.assertIn("RecursionError", reason)

    def test_a_rule_that_returns_something_else_stops_the_run(self):
        reason = self._refused([_fake(1, result="pass")])
        self.assertEqual(
            reason, "rule JAV-FAKE-001 did not return an outcome for A.java"
        )

    def test_findings_on_a_rule_that_is_not_applicable_stop_the_run(self):
        outcome = base.Outcome(False, (base.Finding(1, 1, "x"),))
        reason = self._refused([_fake(1, result=outcome)])
        self.assertEqual(
            reason,
            "rule JAV-FAKE-001 reported findings on A.java but is "
            "not applicable",
        )

    def test_a_later_raising_rule_gives_no_report_of_the_earlier_ones(self):
        rules = [_fake(1, [(1, 1, "a")]), _fake(2, raises=KeyError("k"))]
        self.assertEqual(
            self._refused(rules),
            "rule JAV-FAKE-002 failed on A.java (KeyError)",
        )

    def test_a_rule_that_stops_the_run_with_did_not_run_is_passed_on(self):
        reason = self._refused([_fake(1, raises=DidNotRunError("because"))])
        self.assertEqual(reason, "because")

    def test_a_rule_registered_twice_is_refused(self):
        reason = self._refused([_fake(1), _fake(1)])
        self.assertEqual(reason, "a rule is registered twice")

    def test_a_rule_that_is_not_in_the_catalogue_is_refused(self):
        reason = self._refused([_fake(99)])
        self.assertEqual(reason, "rule JAV-FAKE-099 is not in the catalogue")


class TheTimeLimit(unittest.TestCase):
    def slow(self, clock, nanoseconds: int):
        class Slow(base.Rule):
            rule_id = "JAV-FAKE-001"

            def check_source(self, source):
                clock.now += nanoseconds
                return base.Outcome(True)

        return Slow()

    def test_a_rule_that_takes_exactly_five_seconds_is_allowed(self):
        clock = _Clock()
        (result,) = _run([self.slow(clock, 5_000_000_000)], [_source()], clock)
        self.assertTrue(result.conforms)

    def test_a_rule_that_takes_longer_stops_the_run(self):
        clock = _Clock()
        with self.assertRaises(DidNotRunError) as caught:
            _run([self.slow(clock, 5_000_000_001)], [_source("A.java")], clock)
        self.assertEqual(
            caught.exception.reason,
            "the time limit of 5 seconds was reached at A.java",
        )

    def test_each_file_has_its_own_five_seconds(self):
        clock = _Clock()
        found = _run(
            [self.slow(clock, 3_000_000_000)],
            [_source("a.java"), _source("b.java")],
            clock,
        )
        self.assertEqual(len(found), 2)
