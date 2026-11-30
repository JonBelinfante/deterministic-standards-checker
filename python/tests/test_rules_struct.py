# python-kind: test
"""The structure rules R4-1: STRUCT-001, STRUCT-002 and STRUCT-009."""

import unittest

from pythoncheck.rules import base, struct
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

HEADER = "# python-kind: library\n"
SECRET = "q9z7-VALUE-4411"


def source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def positions(rule, data: bytes | str) -> list:
    return [(f.line, f.column) for f in rule.check(source_of(data)).findings]


class TheParseRule(unittest.TestCase):
    rule = struct.Parses()

    def test_a_file_that_parses_is_applicable_with_no_finding(self):
        outcome = self.rule.check(source_of(HEADER + "x = 1\n"))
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
            (found,) = self.rule.check(source_of(text)).findings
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
        (found,) = self.rule.check(source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_a_file_that_is_not_text_is_not_applicable(self):
        outcome = self.rule.check(source_of(b"\xff\xfe\x00"))
        self.assertFalse(outcome.applicable)

    def test_a_file_with_a_newer_form_is_not_applicable(self):
        text = HEADER + 'x = t"a {b}"\n'
        self.assertFalse(self.rule.check(source_of(text)).applicable)

    def test_an_empty_file_parses(self):
        self.assertTrue(self.rule.check(source_of(b"")).applicable)

    def test_a_file_with_a_byte_order_mark_still_parses(self):
        data = b"\xef\xbb\xbf" + (HEADER + "x = 1\n").encode("utf-8")
        outcome = self.rule.check(source_of(data))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_a_file_with_carriage_returns_still_parses(self):
        data = (HEADER + "x = 1\n").replace("\n", "\r\n")
        self.assertEqual(self.rule.check(source_of(data)).findings, ())

    def test_every_profile_is_judged(self):
        for kind in ("script", "library", "test"):
            text = f"# python-kind: {kind}\ndef f(:\n"
            self.assertEqual(positions(self.rule, text), [(1, 1)])
        self.assertEqual(positions(self.rule, "def f(:\n"), [(1, 1)])


class TheNewerSyntaxRule(unittest.TestCase):
    rule = struct.NoNewerSyntax()

    def test_a_file_with_none_is_applicable_with_no_finding(self):
        outcome = self.rule.check(source_of(HEADER + "x = 1\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_each_form_is_named_by_its_own_words(self):
        text = (HEADER + "def f[T=int](x: T) -> T:\n    return x\n"
                'y = t"a"\ntry:\n    pass\nexcept A, B:\n    pass\n')
        details = [f.detail for f in self.rule.check(source_of(text)).findings]
        self.assertEqual(
            details,
            ["type-parameter default is newer than 3.12",
             "template string is newer than 3.12",
             "except without brackets is newer than 3.12"],
        )

    def test_a_file_that_is_not_text_is_not_applicable(self):
        self.assertFalse(self.rule.check(source_of(b"\xff")).applicable)

    def test_a_file_that_does_not_parse_is_still_judged(self):
        outcome = self.rule.check(source_of(HEADER + "def f(:\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_the_words_never_quote_the_file(self):
        text = f'{HEADER}x = t"{SECRET} {{y}}"\n'
        (found,) = self.rule.check(source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)

    def test_the_position_is_a_character_column(self):
        text = HEADER + 's = "\u00e9\u00e9"; x = t"a"\n'
        self.assertEqual(positions(self.rule, text), [(2, 15)])


class TheDeclarationRule(unittest.TestCase):
    rule = struct.DeclaresItsProfile()

    def test_a_declared_file_has_no_finding(self):
        for kind in ("script", "library", "test"):
            outcome = self.rule.check(source_of(f"# python-kind: {kind}\n"))
            self.assertEqual(outcome, base.Outcome(True, ()))

    def test_a_file_with_no_declaration_fails_at_line_1(self):
        self.assertEqual(positions(self.rule, "x = 1\n"), [(1, 1)])

    def test_a_file_that_is_not_text_has_no_declaration(self):
        self.assertEqual(positions(self.rule, b"\xff\xfe"), [(1, 1)])

    def test_the_words_do_not_quote_the_file(self):
        (found,) = self.rule.check(source_of(f"# {SECRET}\n")).findings
        self.assertNotIn(SECRET, found.detail)


class TheFamily(unittest.TestCase):
    def test_the_rules_are_listed_with_their_identifiers(self):
        self.assertEqual(
            [cls.id for cls in struct.RULES],
            ["PYT-STRUCT-001", "PYT-STRUCT-002", "PYT-STRUCT-009"],
        )

    def test_each_rule_applies_to_every_profile(self):
        for cls in struct.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))


if __name__ == "__main__":
    unittest.main()
