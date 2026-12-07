# python-kind: test
"""The regular expression rules R10-6: RE-001 to RE-006."""

import unittest

from pythoncheck.rules import patterns
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryPatternRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in patterns.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in patterns.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-RE-003": ("S", "L")}
        for cls in patterns.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in patterns.RULES],
            [f"{number:03d}" for number in range(1, 7)])


class ThePatternRules(unittest.TestCase):
    def test_a_pattern_may_be_set_with_an_annotation(self):
        text = (LIB + "import re\nPATTERN: str = r'x'\n"
                "VALUE = re.match(PATTERN, 'y')\n")
        self.assertEqual(_positions(patterns.LiteralPatterns(), text), [])

    def test_a_flag_that_is_not_verbose_does_not_make_a_pattern_verbose(self):
        text = LIB + "import re\nVALUE = re.compile(r'(', re.I)\n"
        self.assertEqual(_positions(patterns.PatternsCompile(), text),
                         [(3, 9)])

    def test_a_verbose_flag_changes_how_a_pattern_compiles(self):
        text = LIB + "import re\nVALUE = re.compile(r'a b # c', re.X)\n"
        self.assertEqual(_positions(patterns.PatternsCompile(), text), [])

    def test_a_call_with_only_other_keywords_has_no_pattern(self):
        text = LIB + "import re\nVALUE = re.compile(flags=re.I)\n"
        self.assertEqual(_positions(patterns.LiteralPatterns(), text), [])
