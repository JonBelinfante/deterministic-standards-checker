# python-kind: test
"""The docstring rules R7-3 and R7-4: DOC-001 to DOC-008."""

import unittest

from pythoncheck.rules import docstrings
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
TEST = "# python-kind: test\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryDocstringRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in docstrings.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_no_name_has_no_finding(self):
        for cls in docstrings.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in docstrings.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in docstrings.RULES],
                         ["001", "002", "003", "004", "005", "006", "007",
                          "008"])


class TheHelpers(unittest.TestCase):
    def test_the_entry_name_drops_the_type_and_the_text(self):
        self.assertEqual(docstrings._entry_name("a: text"), "a")
        self.assertEqual(docstrings._entry_name("a (int): text"), "a")
        self.assertEqual(docstrings._entry_name("*args: more"), "*args")

    def test_the_sections_are_found_with_their_entries(self):
        value = ("Do.\n\n    Args:\n        a: One\n          more.\n"
                 "        b: Two.\n\n    Returns:\n        Text.\n")
        found = docstrings._parse_sections(value)
        self.assertEqual(
            found,
            [("Args:", 2, 4, ["a", "b"]), ("Returns:", 7, 4, ["Text."])])

    def test_a_section_that_runs_to_the_end_of_the_text(self):
        found = docstrings._parse_sections("Do.\n\n  Args:\n    a: One.")
        self.assertEqual(found, [("Args:", 2, 2, ["a"])])

    def test_a_title_on_the_first_line_is_placed_after_the_quotes(self):
        text = LIB + 'def func():\n    """Args:\n    """\n'
        rule = docstrings.DocstringSections()
        self.assertEqual(_positions(rule, text), [(3, 8)])


class TheDocumentedRule(unittest.TestCase):
    rule = docstrings.PublicNamesDocumented()

    def test_a_test_class_by_its_base_is_exempt(self):
        text = (TEST + "import unittest\n\n\nclass Check(unittest.TestCase):\n"
                "    def helper(self):\n        pass\n")
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_exemptions_of_a_test_do_not_reach_a_library(self):
        text = LIB + "def test_one():\n    pass\n"
        self.assertEqual(_positions(self.rule, text), [(2, 1)])

    def test_the_words_say_what_is_wrong(self):
        (found,) = self.rule.check(_source_of(LIB + "def one():\n    pass\n")
                                   ).findings
        self.assertEqual(found.detail, "a public name with no docstring")


class TheSectionRules(unittest.TestCase):
    def test_a_generator_with_a_valued_return_wants_yields(self):
        text = (LIB + 'def func():\n    """Do a thing."""\n    yield 1\n'
                "    return 2\n")
        self.assertEqual(
            _positions(docstrings.ReturnsDocumented(), text), [(3, 5)])

    def test_a_lambda_return_is_not_a_return(self):
        text = LIB + 'def func():\n    """Do a thing."""\n    return\n'
        self.assertEqual(
            _positions(docstrings.ReturnsDocumented(), text), [])

    def test_the_words_say_which_section_is_missing(self):
        text = LIB + 'def func():\n    """Do a thing."""\n    return 1\n'
        (found,) = docstrings.ReturnsDocumented().check(
            _source_of(text)).findings
        self.assertEqual(found.detail, "no `Returns:` section")

    def test_a_class_with_a_documented_init_attribute_in_a_nested_def(self):
        text = (LIB + 'class Holder:\n    """Hold a thing."""\n\n'
                "    def __init__(self):\n        def inner():\n"
                "            pass\n        self.value = 1\n")
        self.assertEqual(
            _positions(docstrings.AttributesListed(), text), [(3, 5)])

    def test_an_attribute_listed_twice_in_init_is_one_attribute(self):
        text = (LIB + 'class Holder:\n    """Hold a thing.\n\n'
                "    Attributes:\n        value: One.\n    \"\"\"\n\n"
                "    def __init__(self):\n        self.value = 1\n"
                "        self.value = 2\n")
        self.assertEqual(
            _positions(docstrings.AttributesListed(), text), [])
