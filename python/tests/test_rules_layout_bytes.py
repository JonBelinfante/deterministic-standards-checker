# python-kind: test
"""The layout rules R5-1: LAY-001 to LAY-004."""

import unittest

from pythoncheck.rules import base, layout_bytes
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


class TheEncodingRule(unittest.TestCase):
    rule = layout_bytes.NoByteOrderMark()

    def test_every_file_is_judged_even_when_it_is_not_text(self):
        self.assertEqual(self.rule.check(_source_of(b"\xff")).applicable, True)
        self.assertEqual(self.rule.check(_source_of(b"")),
                         base.Outcome(True, ()))

    def test_the_words_say_which_fault(self):
        data = b"\xef\xbb\xbf" + b"x = '\xff'\n"
        details = [item.detail for item in self.rule.check(_source_of(data))
                   .findings]
        self.assertEqual(details, ["the file has a byte order mark",
                                   "the bytes are not valid UTF-8"])

    def test_the_first_bad_byte_is_the_one_reported(self):
        self.assertEqual(_positions(self.rule, b"a\n\xff\xfe\n"), [(2, 1)])

    def test_the_words_never_quote_the_bytes(self):
        data = f"x = '{SECRET}'\n".encode() + b"\xff"
        (found,) = self.rule.check(_source_of(data)).findings
        self.assertNotIn(SECRET, found.detail)


class TheLineEndingRule(unittest.TestCase):
    rule = layout_bytes.LineEndings()

    def test_a_file_with_no_cr_is_applicable_with_no_finding(self):
        self.assertEqual(self.rule.check(_source_of(LIB + "x = 1\n")),
                         base.Outcome(True, ()))

    def test_the_first_cr_of_many_is_reported(self):
        data = b"a\nb\r\nc\r\nd\r\n"
        self.assertEqual(_positions(self.rule, data), [(2, 2)])

    def test_a_cr_after_text_that_is_not_utf_8_is_still_found(self):
        self.assertEqual(_positions(self.rule, b"\xffab\r\n"), [(1, 3)])

    def test_the_line_number_agrees_with_the_text_of_the_file(self):
        data = b"a\r\nb\rc\nd\r\n"
        found = _source_of(data)
        self.assertEqual(len(found.lines), 4)
        self.assertEqual(_positions(self.rule, data), [(1, 2)])


class TheIndentationRule(unittest.TestCase):
    rule = layout_bytes.Indentation()

    def test_a_file_with_no_block_is_applicable_with_no_finding(self):
        self.assertEqual(self.rule.check(_source_of(LIB + "x = 1\n")),
                         base.Outcome(True, ()))

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff\t")).applicable)

    def test_a_file_with_a_newer_form_is_still_judged_for_tabs_only(self):
        text = LIB + 'x = t"a"\nif x:\n\ty = 1\n'
        self.assertEqual(_positions(self.rule, text), [(4, 1)])
        text = LIB + 'x = t"a"\nif x:\n  y = 1\n'
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_column_is_that_of_the_tab(self):
        text = LIB + "x = (1,\n  \t2)\n"
        self.assertEqual(_positions(self.rule, text), [(3, 3)])

    def test_only_the_first_tab_line_is_reported(self):
        text = LIB + "if x:\n\ty = 1\n\tz = 2\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_a_block_after_a_dedent_is_judged_from_its_parent(self):
        text = (LIB + "if x:\n    if y:\n        z = 1\n    w = 1\n"
                "if v:\n  u = 1\n")
        self.assertEqual(_positions(self.rule, text), [(7, 1)])

    def test_a_continuation_line_inside_a_block_is_not_judged(self):
        text = LIB + "if x:\n    y = f(1,\n          2)\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_words_say_which_fault(self):
        tab = self.rule.check(_source_of(LIB + "if x:\n\ty = 1\n")).findings
        step = self.rule.check(_source_of(LIB + "if x:\n  y = 1\n")).findings
        self.assertEqual(tab[0].detail, "a line is indented with a tab")
        self.assertEqual(
            step[0].detail,
            "a block is not indented four spaces more than the block "
            "around it")


class TheTrailingSpaceRule(unittest.TestCase):
    rule = layout_bytes.TrailingSpace()

    def test_a_file_that_is_not_text_is_not_judged(self):
        self.assertFalse(self.rule.check(_source_of(b"\xff")).applicable)

    def test_white_space_that_is_not_a_space_or_a_tab_is_not_judged(self):
        self.assertEqual(_positions(self.rule, LIB + "x = 1\x0c\n"), [])

    def test_the_end_of_the_file_is_judged_with_the_lines(self):
        text = LIB + "x = 1 \n\n"
        self.assertEqual(_positions(self.rule, text), [(2, 6), (3, 1)])

    def test_a_file_of_one_line_with_no_newline(self):
        self.assertEqual(_positions(self.rule, "x"), [(1, 2)])

    def test_the_words_say_which_fault(self):
        details = [
            item.detail
            for item in self.rule.check(_source_of("x \n\n")) .findings
        ]
        self.assertEqual(details, ["a line ends with white space",
                                   "the file ends with more than one "
                                   "newline"])
        (found,) = self.rule.check(_source_of("x")).findings
        self.assertEqual(found.detail, "the file does not end with a newline")


class TheFamily(unittest.TestCase):
    def test_every_rule_applies_to_every_profile(self):
        for cls in layout_bytes.RULES:
            self.assertEqual(cls.profiles, ("S", "L", "T"))
        self.assertEqual(
            [cls.rule_id[-3:] for cls in layout_bytes.RULES],
            ["001", "002", "003", "004"])
