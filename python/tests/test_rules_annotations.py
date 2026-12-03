# python-kind: test
"""The typing rules R7-1 and R7-2: TYPE-001 to TYPE-009."""

import unittest

from pythoncheck.rules import annotation_forms, annotations
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
SCRIPT = "#!/usr/bin/env python3\n# python-kind: script\n"
TEST = "# python-kind: test\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryTypingRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in annotations.RULES:
            if cls is annotations.NoTypeComments:
                continue
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in annotations.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_of_the_standard(self):
        profiles = {cls.rule_id[-3:]: cls.profiles
                    for cls in (*annotations.RULES,
                                *annotation_forms.RULES)}
        both = ("S", "L", "T")
        self.assertEqual(profiles, {
            "001": ("S", "L"), "002": ("S", "L"), "003": both,
            "004": both, "005": both, "006": both, "007": both,
            "008": both, "009": both})


class TheParameterRules(unittest.TestCase):
    def test_a_script_is_judged_and_a_test_is_not(self):
        text = "def func(a):\n    pass\n"
        rule = annotations.PublicParametersAnnotated()
        self.assertEqual(_positions(rule, SCRIPT + text), [(3, 10)])
        self.assertFalse(rule.check(_source_of(TEST + text)).applicable)

    def test_a_vararg_named_self_is_not_the_first_parameter(self):
        text = LIB + "def func(*self) -> None:\n    pass\n"
        rule = annotations.PublicParametersAnnotated()
        self.assertEqual(_positions(rule, text), [(2, 11)])

    def test_the_words_say_what_is_wrong(self):
        (found,) = annotations.PublicReturnsAnnotated().check(
            _source_of(LIB + "def func():\n    pass\n")).findings
        self.assertEqual(found.detail, "a function with no return annotation")


class TheTypeForms(unittest.TestCase):
    def test_a_first_any_is_the_only_any_the_rule_sees_in_a_signature(self):
        text = LIB + "def func(a: Any, b: Any) -> Any:\n    pass\n"
        rule = annotations.NoAnyInSignatures()
        self.assertEqual(len(_positions(rule, text)), 3)

    def test_a_bare_generic_on_a_dotted_name_with_parameters_is_fine(self):
        text = (LIB + "def func(a: collections.abc.Sequence[int]) -> None:\n"
                "    pass\n")
        self.assertEqual(
            _positions(annotation_forms.ParameterisedGenerics(), text), [])

    def test_a_dotted_name_that_nothing_imports_is_still_judged(self):
        text = LIB + "def func(a: other.Sequence) -> None:\n    pass\n"
        self.assertEqual(
            _positions(annotation_forms.ParameterisedGenerics(), text),
            [(2, 13)])

    def test_a_dotted_type_variable_call_is_a_call_of_a_type_factory(self):
        text = LIB + "T = typing.TypeVar('T')\n"
        self.assertEqual(
            _positions(annotation_forms.TypeAliasSyntax(), text), [(2, 1)])

    def test_a_call_of_another_function_is_not_a_type_factory(self):
        text = LIB + "T = make('T')\nS = Other.TypeVar\n"
        self.assertEqual(
            _positions(annotation_forms.TypeAliasSyntax(), text), [])

    def test_a_nested_union_of_types_is_a_type(self):
        text = LIB + "Alias = int | str | None\n"
        self.assertEqual(
            _positions(annotation_forms.TypeAliasSyntax(), text), [(2, 1)])

    def test_a_union_of_a_value_and_a_type_is_not_a_type(self):
        text = LIB + "Alias = int | 1\nOther = call() | None\n"
        self.assertEqual(
            _positions(annotation_forms.TypeAliasSyntax(), text), [])

    def test_a_string_annotation_for_a_class_defined_later_in_a_class(self):
        text = (LIB + "class A:\n    def m(self) -> 'Later':\n"
                "        pass\n\n\nclass Later:\n    pass\n")
        self.assertEqual(_positions(annotations.NoStringAnnotations(), text),
                         [])

    def test_a_file_that_does_not_parse_is_not_judged_for_type_comments(self):
        text = LIB + "x = = 1  # type: int\n"
        self.assertEqual(_positions(annotations.NoTypeComments(), text), [])

    def test_a_lambda_default_of_none_is_not_judged(self):
        text = LIB + "f = lambda a=None: a\n"
        self.assertEqual(_positions(annotations.NoImplicitOptional(), text),
                         [])
