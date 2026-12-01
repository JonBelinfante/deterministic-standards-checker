# python-kind: test
"""The layout rules R5-2: LAY-005 to LAY-008."""

import unittest

from pythoncheck import standard
from pythoncheck.rules import layout_lines
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"
SECRET = "q9z7-VALUE-4411"


def _source_of(data: bytes | str) -> Source:
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, data: bytes | str) -> list[object]:
    return [(item.line, item.column)
            for item in rule.check(_source_of(data)).findings]


class TheLineLengthRule(unittest.TestCase):
    rule = layout_lines.LineLength()

    def test_a_file_with_no_long_line_is_applicable_with_no_finding(self):
        outcome = self.rule.check(_source_of(LIB + "x = 1\n"))
        self.assertEqual((outcome.applicable, outcome.findings), (True, ()))

    def test_a_file_that_does_not_parse_is_still_judged(self):
        text = LIB + "x = = " + "n" * 80 + "\n"
        self.assertEqual(_positions(self.rule, text), [(2, 80)])

    def test_the_words_name_the_limit_and_not_the_line(self):
        text = LIB + "x = '" + SECRET * 5 + " ' + 'b'\n"
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertEqual(found.detail,
                         "the line is longer than 79 characters")

    def test_a_line_in_a_file_with_a_newer_form_is_judged(self):
        text = LIB + 'x = t"a"  # ' + "n" * 70 + "\n"
        self.assertEqual(_positions(self.rule, text), [(2, 80)])

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff" * 99)).applicable)


class TheCommentLengthRule(unittest.TestCase):
    rule = layout_lines.CommentAndDocstringLength()

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff" * 99)).applicable)

    def test_a_docstring_in_a_file_that_does_not_parse_is_not_judged(self):
        text = LIB + '"""Do a thing.\n\n' + "n " * 40 + '\n"""\nx = = 1\n'
        self.assertEqual(_positions(self.rule, text), [])
        text = LIB + 'x = = 1\n"""Do a thing.\n\n' + "n " * 40 + '\n"""\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_comment_in_a_file_with_a_newer_form_is_not_judged(self):
        text = LIB + 'x = t"a"\n# ' + "n" * 80 + "\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_line_that_is_both_a_comment_and_a_docstring_is_reported_once(
        self,
    ):
        text = LIB + '"""Do a thing.\n# ' + "n " * 40 + '\n"""\n'
        self.assertEqual(_positions(self.rule, text), [(3, 73)])

    def test_a_docstring_that_is_one_line_is_judged_with_its_quotes(self):
        text = LIB + '"""' + "n " * 35 + 'n."""\n'
        self.assertEqual(_positions(self.rule, text), [(2, 73)])

    def test_the_limit_is_the_one_of_the_standard(self):
        (found,) = self.rule.check(
            _source_of(LIB + "# " + "n" * 71 + "\n")).findings
        self.assertIn("72", found.detail)


class TheDirectionRule(unittest.TestCase):
    rule = layout_lines.TextDirection()

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff\x01")).applicable)

    def test_a_string_in_an_f_string_is_judged(self):
        text = LIB + 'y = 1\nx = f"a\x01{y}b"\n'
        self.assertEqual(_positions(self.rule, text), [(3, 8)])

    def test_the_words_say_which_fault_and_quote_nothing(self):
        text = LIB + f'x = "{SECRET}\u202e\x01"\n'
        details = [item.detail for item in self.rule.check(_source_of(text))
                   .findings]
        self.assertEqual(details, ["a character that changes the direction "
                                   "of text",
                                   "a control character inside a string"])

    def test_bytes_literals_are_strings_too(self):
        text = LIB + 'x = b"a\x01"\n'
        self.assertEqual(_positions(self.rule, text), [(2, 8)])

    def test_a_file_with_a_newer_form_still_has_its_directions_checked(self):
        text = LIB + 'x = t"a\u202e"\n'
        self.assertEqual(_positions(self.rule, text), [(2, 8)])


class TheConfusableRule(unittest.TestCase):
    rule = layout_lines.ConfusableCharacters()

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)

    def test_every_character_of_the_list_is_found(self):
        for char in standard.CONFUSABLES:
            with self.subTest(char=hex(ord(char))):
                self.assertEqual(
                    _positions(self.rule, LIB + f"# a{char}b\n"), [(2, 4)])

    def test_the_words_quote_nothing(self):
        text = LIB + f'x = "{SECRET}\u0430"\n'
        (found,) = self.rule.check(_source_of(text)).findings
        self.assertNotIn(SECRET, found.detail)


class TheFamily(unittest.TestCase):
    def test_every_rule_applies_to_every_profile(self):
        for cls in layout_lines.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual([cls.rule_id[-3:] for cls in layout_lines.RULES],
                         ["005", "006", "007", "008"])
