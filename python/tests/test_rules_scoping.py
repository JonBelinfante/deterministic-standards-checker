# python-kind: test
"""The scope rules R11-3: SCOPE-001 to SCOPE-008."""

import unittest

from pythoncheck.rules import scoping
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryScopeRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in scoping.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in scoping.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {}
        for cls in scoping.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in scoping.RULES],
            ["001", "002", "003", "004", "005", "007", "008"])
