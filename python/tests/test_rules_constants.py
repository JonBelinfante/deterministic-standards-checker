# python-kind: test
"""The constant rules R9-7: NUM-001 and NUM-002."""

import unittest

from pythoncheck.rules import constants
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryConstantRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in constants.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in constants.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_rules_apply_to_scripts_and_libraries_only(self):
        for cls in constants.RULES:
            self.assertEqual(cls.profiles, ("S", "L"), cls.rule_id)
        self.assertEqual(
            [cls.rule_id for cls in constants.RULES],
            ["PYT-NUM-001", "PYT-NUM-002"])


class TheNumberRule(unittest.TestCase):
    def test_a_keyword_only_parameter_with_no_default_is_allowed(self):
        text = LIB + "def func(*, a, b=30):\n    return a + b\n"
        self.assertEqual(_positions(constants.NamedNumbers(), text), [])

    def test_an_annotation_with_no_value_is_not_a_constant(self):
        text = LIB + "LIMIT: int\nother = 30\n"
        self.assertEqual(_positions(constants.NamedNumbers(), text),
                         [(3, 9)])

    def test_a_tuple_target_is_not_a_constant(self):
        text = LIB + "FIRST, SECOND = 30, 40\n"
        self.assertEqual(len(_positions(constants.NamedNumbers(), text)), 2)

    def test_a_class_base_that_is_a_call_is_not_an_enum(self):
        text = LIB + "class Holder(make()):\n    RED = 5\n"
        self.assertEqual(_positions(constants.NamedNumbers(), text),
                         [(3, 11)])


class TheStringRule(unittest.TestCase):
    def test_the_finding_is_at_the_first_string_over_the_limit(self):
        text = LIB + "A = 'x'\nB = 'x'\nC = 'x'\n"
        self.assertEqual(_positions(constants.RepeatedStrings(), text),
                         [(4, 5)])
