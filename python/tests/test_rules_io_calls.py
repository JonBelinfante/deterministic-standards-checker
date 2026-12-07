# python-kind: test
"""The input and output rules R10-5: IO-001 to IO-006."""

import unittest

from pythoncheck.rules import io_calls
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryIoRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in io_calls.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in io_calls.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-IO-006": ("L",)}
        for cls in io_calls.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in io_calls.RULES],
            [f"{number:03d}" for number in range(1, 7)])


class TheIoRules(unittest.TestCase):
    def test_a_mode_that_is_not_text_needs_no_encoding(self):
        text = LIB + "VALUE = open('a', 'rb')\n"
        self.assertEqual(_positions(io_calls.EncodingOfText(), text), [])

    def test_a_call_with_no_dotted_name_is_not_a_network_call(self):
        text = LIB + "VALUE = make()(1)\n"
        self.assertEqual(_positions(io_calls.NetworkTimeout(), text), [])
