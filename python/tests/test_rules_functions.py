# python-kind: test
"""The function rules R8-1 and R8-2: FUNC-001 to FUNC-011."""

import unittest

from pythoncheck.rules import functions
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
SCRIPT = "#!/usr/bin/env python3\n# python-kind: script\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryFunctionRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in functions.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_no_function_has_no_finding(self):
        for cls in functions.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_of_the_standard(self):
        profiles = {cls.rule_id[-3:]: cls.profiles for cls in functions.RULES}
        both = ("S", "L", "T")
        self.assertEqual(profiles, {
            "001": both, "002": both, "003": both, "004": both,
            "005": both, "006": both, "007": both, "008": both,
            "009": ("L",), "010": both, "011": both})


class TheLimits(unittest.TestCase):
    def test_the_words_say_which_limit(self):
        text = LIB + "def func(a, b, c, d, e, g):\n    pass\n"
        (found,) = functions.ParameterLimit().check(
            _source_of(text)).findings
        self.assertEqual(
            found.detail, "a function with more parameters than the limit")

    def test_a_lambda_is_not_a_function_here(self):
        text = LIB + "value = lambda a, b, c, d, e, g: 1\n"
        self.assertEqual(_positions(functions.ParameterLimit(), text), [])


class TheDefaults(unittest.TestCase):
    def test_a_default_in_a_script_is_judged_too(self):
        text = SCRIPT + "def func(a=[]):\n    pass\n"
        self.assertEqual(_positions(functions.NoMutableDefaults(), text),
                         [(3, 12)])

    def test_a_keyword_only_parameter_with_no_default_is_skipped(self):
        text = LIB + "def func(*, a, b=1):\n    pass\n"
        self.assertEqual(_positions(functions.NoMutableDefaults(), text), [])


class TheBooleanRule(unittest.TestCase):
    rule = functions.BooleanKeywordOnly()

    def test_a_default_that_is_a_number_is_not_a_boolean(self):
        text = LIB + "def func(a=1, b=0):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_keyword_only_boolean_default_is_fine(self):
        text = LIB + "def func(*, a=True):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_default_before_a_parameter_with_none_is_paired_right(self):
        text = LIB + "def func(a, b=True, c=1):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [(2, 13)])


class TheNestedRule(unittest.TestCase):
    rule = functions.NestedFunctionUsesLocals()

    def test_a_class_inside_a_function_is_not_a_nested_function(self):
        text = LIB + "def outer():\n    class Inner:\n        pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_method_in_a_class_in_a_function_is_not_judged(self):
        text = (LIB + "def outer():\n    class Inner:\n"
                "        def method(self):\n            return 1\n")
        self.assertEqual(_positions(self.rule, text), [])


class TheReduceRule(unittest.TestCase):
    rule = functions.NoReduce()

    def test_a_reduce_name_that_is_used_but_not_called_is_not_judged(self):
        text = LIB + "from functools import reduce\n\nvalue = reduce\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_reduce_of_another_module_is_not_judged(self):
        text = LIB + "import other\n\nvalue = other.reduce(max, [1])\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_words_say_what_is_wrong(self):
        text = LIB + "import functools\n\nvalue = functools.reduce(max, [1])\n"
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertEqual(found.detail, "a call of `functools.reduce`")
