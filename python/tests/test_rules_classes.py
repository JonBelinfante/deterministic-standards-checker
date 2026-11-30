# python-kind: test
"""The class and data rules R8-3 to R8-5: CLS-001 to DATA-006."""

import unittest

from pythoncheck.rules import classes, data
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryClassRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in classes.RULES + data.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_no_class_has_no_finding(self):
        for cls in classes.RULES + data.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in classes.RULES + data.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"), cls.rule_id)
        self.assertEqual([cls.rule_id[-3:] for cls in classes.RULES],
                         ["001", "002", "003", "004", "005", "006", "007",
                          "008", "009", "010", "011"])
        self.assertEqual([cls.rule_id[-3:] for cls in data.RULES],
                         ["001", "002", "003", "006"])


class TheSizeRule(unittest.TestCase):
    rule = classes.ClassSize()

    def test_the_words_say_which_limit(self):
        text = LIB + "class Holder:\n" + "".join(
            f"    def m{i}(self):\n        pass\n" for i in range(16))
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertEqual(found.detail,
                         "a class with more methods than the limit")

    def test_an_attribute_set_twice_counts_once(self):
        text = LIB + "class Holder:\n    def __init__(self):\n" + "".join(
            f"        self.v{i % 10} = 1\n" for i in range(30))
        self.assertEqual(_positions(self.rule, text), [])

    def test_an_attribute_of_another_object_is_not_counted(self):
        text = LIB + "class Holder:\n    def method(self, other):\n" + "".join(
            f"        other.v{i} = 1\n" for i in range(12))
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_class_level_tuple_target_is_not_counted(self):
        text = LIB + "class Holder:\n    first, second = 1, 2\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheDepthRule(unittest.TestCase):
    rule = classes.InheritanceDepth()

    def test_a_class_that_is_its_own_base_does_not_loop(self):
        text = LIB + "class A(A):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_two_classes_that_are_each_others_bases_do_not_loop(self):
        text = LIB + "class A(B):\n    pass\n\n\nclass B(A):\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheDataRules(unittest.TestCase):
    def test_a_method_that_is_not_init_is_not_a_data_class(self):
        text = (LIB + "class Holder:\n    def show(self, a):\n"
                "        self.a = a\n")
        self.assertEqual(_positions(data.PlainDataClass(), text), [])

    def test_an_assignment_to_two_targets_is_not_a_plain_store(self):
        text = (LIB + "class Holder:\n    def __init__(self, a):\n"
                "        self.a = self.b = a\n")
        self.assertEqual(_positions(data.PlainDataClass(), text), [])

    def test_an_assignment_to_a_name_is_not_a_store_on_self(self):
        text = (LIB + "class Holder:\n    def __init__(self, a):\n"
                "        other = a\n")
        self.assertEqual(_positions(data.PlainDataClass(), text), [])
