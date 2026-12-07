# python-kind: test
"""The logging rules R10-3: LOG-001 to LOG-006."""

import unittest

from pythoncheck.rules import logs
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryLogRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in logs.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in logs.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {
            "PYT-LOG-001": ("S", "L"), "PYT-LOG-002": ("S", "L"),
            "PYT-LOG-004": ("S",), "PYT-LOG-005": ("L",),
        }
        for cls in logs.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in logs.RULES],
            [f"{number:03d}" for number in range(1, 7)])


class TheLogRules(unittest.TestCase):
    def test_findings_of_a_handler_and_of_a_call_come_in_file_order(self):
        text = (LIB + "def func(logger):\n    logger.exception('a')\n"
                "    try:\n        pass\n    except ValueError:\n"
                "        logger.error('b')\n")
        self.assertEqual(_positions(logs.UseException(), text),
                         [(3, 5), (7, 9)])
