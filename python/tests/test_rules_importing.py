# python-kind: test
"""The import rules R6-3 and R6-4: IMP-001 to IMP-008."""

import ast
import unittest

from pythoncheck.rules import importing
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
CHECKING = "from typing import TYPE_CHECKING\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[object]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EveryImportRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in importing.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_no_import_has_no_finding(self):
        for cls in importing.RULES:
            outcome = cls().check(_source_of(LIB + "value = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_every_rule_applies_to_every_profile(self):
        for cls in importing.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in importing.RULES],
                         ["001", "002", "003", "004", "005", "006", "007",
                          "008"])


class TheHelpers(unittest.TestCase):
    def test_the_path_of_an_import(self):
        def path(text: str) -> str:
            return importing.path_of(ast.parse(text).body[0])

        self.assertEqual(path("import a.b"), "a.b")
        self.assertEqual(path("from a.b import c"), "a.b")
        self.assertEqual(path("from .a import c"), ".a")
        self.assertEqual(path("from . import c"), ".")

    def test_the_leading_statements(self):
        tree = ast.parse(
            '"""D."""\nimport os\n__all__ = []\nx = 1\nimport sys\n')
        self.assertEqual(importing.leading_count(tree), 3)

    def test_a_docstring_that_is_not_first_is_code(self):
        tree = ast.parse('x = 1\n"""D."""\n')
        self.assertEqual(importing.leading_count(tree), 0)


class TheTopRule(unittest.TestCase):
    rule = importing.ImportsAtTop()

    def test_an_import_in_a_block_that_is_not_type_checking_in_a_function(
        self,
    ):
        text = LIB + "def func(x):\n    if x:\n        import os\n"
        self.assertEqual(_positions(self.rule, text), [(4, 9)])

    def test_a_relative_import_is_judged_for_place_only(self):
        text = LIB + "x = 1\nfrom . import y\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])


class TheGroupRule(unittest.TestCase):
    rule = importing.ImportGroups()

    def test_a_relative_import_is_in_the_other_group(self):
        text = LIB + "import os\n\nfrom . import value\n"
        self.assertEqual(_positions(self.rule, text), [])
        text = LIB + "from . import value\n\nimport os\n"
        self.assertEqual(_positions(self.rule, text), [(4, 1)])

    def test_the_words_say_which_fault(self):
        text = (LIB + "import sys\nimport os\nimport numpy\n\nimport yaml\n"
                "import mine\n")
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, [
            "imports are not sorted by module path",
            "the two groups of imports need one blank line between them",
            "a blank line inside a group of imports",
            "imports are not sorted by module path",
        ])

    def test_imports_in_a_type_checking_block_are_not_in_the_groups(self):
        text = (LIB + "import os\n" + CHECKING + "\nimport yaml\n\n"
                "if TYPE_CHECKING:\n    import zlib\n")
        self.assertEqual(_positions(self.rule, text), [])


class TheTypeCheckingRules(unittest.TestCase):
    def test_an_if_with_a_call_for_a_test_is_not_a_block(self):
        text = LIB + "if f():\n    value = 1\n"
        self.assertEqual(
            _positions(importing.TypeCheckingBlock(), text), [])

    def test_a_name_used_in_a_function_scope_that_shadows_it_is_not_judged(
        self,
    ):
        text = (LIB + CHECKING + "\nif TYPE_CHECKING:\n    import os\n\n\n"
                "def func(os):\n    return os\n")
        self.assertEqual(_positions(importing.TypeCheckingNames(), text), [])

    def test_the_words_do_not_name_the_import(self):
        text = (LIB + CHECKING + "\nif TYPE_CHECKING:\n    import os\n\n\n"
                "value = os.sep\n")
        (found,) = importing.TypeCheckingNames().check(
            _source_of(text)).findings
        self.assertEqual(found.detail, "a name imported for type checking "
                                       "is used outside an annotation")
