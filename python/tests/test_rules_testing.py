# python-kind: test
"""The test rules R11-4: TEST-001."""

import unittest

from pythoncheck.rules import testing
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryTestRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in testing.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in testing.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-TEST-001": ("T",)}
        for cls in testing.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in testing.RULES],
            ["001"])

    def test_a_call_with_no_positional_argument_expects_nothing_broad(self):
        text = ("# python-kind: test\nimport pytest\n\n\ndef test_value():\n"
                "    with pytest.raises(match='x'):\n        pass\n")
        self.assertEqual(_positions(testing.SpecificRaises(), text), [])
