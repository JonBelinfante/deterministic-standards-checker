# python-kind: test
"""The performance rules R9-7: PERF-001 to PERF-006."""

import unittest

from pythoncheck.rules import performance
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryPerformanceRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in performance.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in performance.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in performance.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"), cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in performance.RULES],
            ["001", "002", "003", "004", "005", "006"])


class ThePerformanceRules(unittest.TestCase):
    def test_a_boolean_index_is_not_the_first_item(self):
        text = LIB + "VALUE = sorted(a)[False]\n"
        self.assertEqual(_positions(performance.SortedForOne(), text), [])

    def test_findings_of_the_length_come_in_file_order(self):
        text = (LIB + "def func(a):\n    if len(a):\n        pass\n"
                "    return len(a) == 0\n")
        self.assertEqual(_positions(performance.LenAsTruth(), text),
                         [(3, 8), (5, 12)])

    def test_a_string_in_a_function_and_at_module_level_are_both_found(self):
        text = (LIB + "OUT = ''\nfor a in OUT:\n    OUT += a\n\n\n"
                "def func(b):\n    for a in b:\n        b += 'x'\n")
        self.assertEqual(_positions(performance.StringConcatenation(), text),
                         [(4, 5), (9, 9)])
