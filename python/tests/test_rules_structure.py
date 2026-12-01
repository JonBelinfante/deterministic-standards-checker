# python-kind: test
"""The structure rules R4-1: STRUCT-001, STRUCT-002 and STRUCT-009."""

import unittest

from pythoncheck.rules import base, structure
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

HEADER = "# python-kind: library\n"
SECRET = "q9z7-VALUE-4411"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


class TheParseRule(unittest.TestCase):
    rule = structure.Parses()

    def test_a_file_that_parses_is_applicable_with_no_finding(self):
        outcome = self.rule.check(_source_of(HEADER + "x = 1\n"))
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_each_kind_of_fault_has_its_own_fixed_words(self):
        cases = {
            "syntax": HEADER + "def f(:\n",
            "tokens": HEADER + "x = (1,\n",
            "nesting": HEADER + "x = " + "(" * 101 + "1" + ")" * 101 + "\n",
            "integer": HEADER + "x = 1" + "0" * 4000 + "\n",
        }
        details = {}
        for kind, text in cases.items():
            (found,) = self.rule.check(_source_of(text)).findings
            details[kind] = found.detail
        self.assertEqual(
            details,
            {"syntax": "Python does not accept this syntax",
             "tokens": "Python does not accept this syntax",
             "nesting": "the nesting is deeper than the checker reads",
             "integer": "an integer literal has too many digits"},
        )

    def test_the_words_never_quote_the_file(self):
        text = f'{HEADER}x = "{SECRET}" +\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_file_that_is_not_text_is_not_applicable(self):
        outcome = self.rule.check(_source_of(b"\xff\xfe\x00"))
        self.assertFalse(outcome.applicable)

    def test_a_file_with_a_newer_form_is_not_applicable(self):
        text = HEADER + 'x = t"a {b}"\n'
        self.assertFalse(self.rule.check(_source_of(text)).applicable)

    def test_an_empty_file_parses(self):
        self.assertTrue(self.rule.check(_source_of(b"")).applicable)

    def test_a_file_with_a_byte_order_mark_still_parses(self):
        data = b"\xef\xbb\xbf" + (HEADER + "x = 1\n").encode("utf-8")
        outcome = self.rule.check(_source_of(data))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_a_file_with_carriage_returns_still_parses(self):
        data = (HEADER + "x = 1\n").replace("\n", "\r\n")
        self.assertEqual(self.rule.check(_source_of(data)).findings, ())

    def test_every_profile_is_judged(self):
        for kind in ("script", "library", "test"):
            text = f"# python-kind: {kind}\ndef f(:\n"
            self.assertEqual(_positions(self.rule, text), [(1, 1)])
        self.assertEqual(_positions(self.rule, "def f(:\n"), [(1, 1)])


class TheNewerSyntaxRule(unittest.TestCase):
    rule = structure.NoNewerSyntax()

    def test_a_file_with_none_is_applicable_with_no_finding(self):
        outcome = self.rule.check(_source_of(HEADER + "x = 1\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_each_form_is_named_by_its_own_words(self):
        text = (HEADER + "def f[T=int](x: T) -> T:\n    return x\n"
                'y = t"a"\ntry:\n    pass\nexcept A, B:\n    pass\n')
        details = [
            item.detail for item in self.rule.check(_source_of(text)).findings
        ]
        self.assertEqual(
            details,
            ["type-parameter default is newer than 3.12",
             "template string is newer than 3.12",
             "except without brackets is newer than 3.12"],
        )

    def test_a_file_that_is_not_text_is_not_applicable(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)

    def test_a_file_that_does_not_parse_is_still_judged(self):
        outcome = self.rule.check(_source_of(HEADER + "def f(:\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_the_words_never_quote_the_file(self):
        text = f'{HEADER}x = t"{SECRET} {{y}}"\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_the_position_is_a_character_column(self):
        text = HEADER + 's = "\u00e9\u00e9"; x = t"a"\n'
        self.assertEqual(_positions(self.rule, text), [(2, 15)])


class TheDeclarationRule(unittest.TestCase):
    rule = structure.DeclaresItsProfile()

    def test_a_declared_file_has_no_finding(self):
        for kind in ("script", "library", "test"):
            outcome = self.rule.check(_source_of(f"# python-kind: {kind}\n"))
            self.assertEqual(outcome, base.Outcome(True, ()))

    def test_a_file_with_no_declaration_fails_at_line_1(self):
        self.assertEqual(_positions(self.rule, "x = 1\n"), [(1, 1)])

    def test_a_file_that_is_not_text_has_no_declaration(self):
        self.assertEqual(_positions(self.rule, b"\xff\xfe"), [(1, 1)])

    def test_the_words_do_not_quote_the_file(self):
        (found,) = self.rule.check(_source_of(f"# {SECRET}\n")).findings
        self.assertNotIn(SECRET, found.detail)


class TheLengthRule(unittest.TestCase):
    rule = structure.FileLength()

    def lines(self, count: int, ending: str = "\n") -> str:
        return HEADER + "# line\n" * (count - 2) + "# last" + ending

    def test_500_lines_pass_and_501_fail_at_line_501(self):
        self.assertEqual(_positions(self.rule, self.lines(500)), [])
        self.assertEqual(_positions(self.rule, self.lines(501)), [(501, 1)])

    def test_the_last_line_counts_without_a_line_ending(self):
        self.assertEqual(_positions(self.rule, self.lines(500, "")), [])
        self.assertEqual(_positions(self.rule, self.lines(501, "")),
                         [(501, 1)])

    def test_blank_lines_count(self):
        text = HEADER + "\n" * 500
        self.assertEqual(_positions(self.rule, text), [(501, 1)])

    def test_every_profile_is_judged(self):
        for kind in ("script", "library", "test"):
            text = f"# python-kind: {kind}\n" + "# line\n" * 500
            self.assertEqual(_positions(self.rule, text), [(501, 1)])
        self.assertEqual(_positions(self.rule, "# line\n" * 501), [(501, 1)])

    def test_a_file_that_does_not_parse_is_still_judged(self):
        text = HEADER + "def (:\n" + "# line\n" * 500
        self.assertEqual(_positions(self.rule, text), [(501, 1)])

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff" * 600)).applicable)

    def test_the_limit_is_the_one_of_the_standard(self):
        (found,) = self.rule.check(_source_of(self.lines(501))).findings
        self.assertEqual(found.detail, "the file is longer than 500 lines")


class TheOrderRule(unittest.TestCase):
    rule = structure.ModuleOrder()

    def test_the_four_parts_in_order_have_no_finding(self):
        text = (HEADER + '"""Doc."""\nfrom __future__ import annotations\n'
                '__all__ = []\n__version__ = "1"\nimport os\nx = os\n')
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_dunder_assignment_after_an_import_is_out_of_order(self):
        text = HEADER + "import os\n__all__ = []\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_every_late_statement_is_reported(self):
        text = (HEADER + 'import os\n__all__ = []\n__version__ = "1"\n'
                'x: int = 1\n__author__: str = "a"\n')
        self.assertEqual(_positions(self.rule, text), [(3, 1), (4, 1), (6, 1)])

    def test_an_augmented_all_counts_as_a_dunder_assignment(self):
        text = HEADER + "import os\n__all__ += []\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_code_is_not_judged_and_a_late_import_is_imp_003(self):
        text = HEADER + "x = 1\nimport os\n"
        self.assertEqual(_positions(self.rule, text), [])
        text = HEADER + 'import os\nx = 1\n__version__ = "1"\n'
        self.assertEqual(_positions(self.rule, text), [(4, 1)])

    def test_a_docstring_that_is_not_first_is_code(self):
        text = HEADER + 'x = 1\n"""Not the docstring."""\nimport os\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(HEADER + "def (:\n"))
                         .applicable)

    def test_an_empty_file_is_in_order(self):
        self.assertEqual(self.rule.check(_source_of(HEADER)),
                         base.Outcome(True, ()))

    def test_every_profile_is_judged(self):
        for kind in ("script", "library", "test"):
            text = f"# python-kind: {kind}\nimport os\n__all__ = []\n"
            self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_a_name_that_is_not_a_dunder_is_not_a_dunder_assignment(self):
        text = HEADER + "import os\n_private_ = 1\n__x = 2\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheFamily(unittest.TestCase):
    def test_the_rules_apply_to_the_profiles_of_the_standard(self):
        profiles = {cls.rule_id[-3:]: cls.profiles for cls in structure.RULES}
        self.assertEqual(
            profiles,
            {"001": ("S", "L", "T"), "002": ("S", "L", "T"),
             "005": ("S", "L", "T"), "007": ("S", "L", "T"),
             "009": ("S", "L", "T")},
        )
