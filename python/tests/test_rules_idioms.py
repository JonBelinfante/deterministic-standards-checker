# python-kind: test
"""The idiom rules R9-4 to R9-6: IDIOM-001 to IDIOM-017."""

import unittest

from pythoncheck.rules import idioms
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryIdiomRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in idioms.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in idioms.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in idioms.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"), cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in idioms.RULES],
            [f"{number:03d}" for number in range(1, 18)])


class TheIdiomRules(unittest.TestCase):
    def test_findings_come_in_the_order_of_the_file(self):
        text = (LIB + "def func(table, key):\n"
                "    for item in range(len(table)):\n"
                "        print(key in table.keys())\n"
                "    return [x for x in table.keys()]\n")
        self.assertEqual(
            _positions(idioms.AvoidDictKeys(), text), [(4, 15), (5, 24)])

    def test_a_comparison_in_a_chain_is_judged_pair_by_pair(self):
        text = LIB + "VALUE = 1 < 2 is 3\n"
        self.assertEqual(_positions(idioms.IsWithLiterals(), text),
                         [(2, 9)])

    def test_an_is_pair_of_names_in_a_chain_is_allowed(self):
        text = LIB + "VALUE = a < b is c\n"
        self.assertEqual(_positions(idioms.IsWithLiterals(), text), [])

    def test_an_elif_with_a_read_is_judged(self):
        text = (LIB + "def func(a, table, key):\n    if a:\n        pass\n"
                "    elif key in table:\n        return table[key]\n"
                "    else:\n        return 0\n")
        self.assertEqual(len(_positions(idioms.GetWithDefault(), text)), 1)

    def test_a_comparison_of_a_name_with_a_name_in_a_loop_is_allowed(self):
        text = LIB + "VALUE = [x for x in y if x == z]\n"
        self.assertEqual(_positions(idioms.ConstantComparisons(), text), [])
