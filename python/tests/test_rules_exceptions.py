# python-kind: test
"""The exception rules R10-1 and R10-2: ERR-001 to ERR-012."""

import unittest

from pythoncheck.rules import exceptions
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryExceptionRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in exceptions.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in exceptions.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-ERR-002": ("L",), "PYT-ERR-009": ("S", "L")}
        for cls in exceptions.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in exceptions.RULES],
            [f"{number:03d}" for number in range(1, 13)])


class TheExceptionRules(unittest.TestCase):
    def test_a_raise_from_a_constant_that_is_not_none_has_no_cause(self):
        text = (LIB + "def func():\n    try:\n        pass\n"
                "    except ValueError:\n        raise KeyError from 5\n")
        self.assertEqual(_positions(exceptions.CauseOfRaise(), text),
                         [(6, 9)])

    def test_a_handler_in_a_try_star_is_judged(self):
        text = (LIB + "def func():\n    try:\n        pass\n"
                "    except* ValueError:\n        pass\n")
        self.assertEqual(_positions(exceptions.EmptyHandler(), text),
                         [(5, 5)])

    def test_a_raise_with_nothing_raised_is_not_an_exit(self):
        text = LIB + "def func():\n    raise\n"
        self.assertEqual(_positions(exceptions.ExitOutsideMain(), text), [])

    def test_a_raise_of_a_subscript_is_not_a_broad_class(self):
        text = LIB + "def func(a):\n    raise a[0]\n"
        self.assertEqual(
            _positions(exceptions.RaiseBroadException(), text), [])
