# python-kind: test
"""The dynamism rules R10-4: DYN-001 to DYN-008."""

import unittest

from pythoncheck.rules import dynamism
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryDynamismRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in dynamism.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in dynamism.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-DYN-004": ("S", "L")}
        for cls in dynamism.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in dynamism.RULES],
            [f"{number:03d}" for number in range(1, 9)])


class TheDynamismRules(unittest.TestCase):
    def test_a_class_with_a_metaclass_and_a_hook_has_two_findings(self):
        text = (LIB + "class First(metaclass=Meta):\n"
                "    def __init_subclass__(cls):\n        pass\n")
        self.assertEqual(_positions(dynamism.Metaclasses(), text),
                         [(2, 1), (3, 5)])

    def test_a_delete_of_a_watched_item_is_a_change(self):
        text = LIB + "import sys\ndel sys.modules['x']\n"
        self.assertEqual(_positions(dynamism.SystemState(), text), [(3, 5)])
