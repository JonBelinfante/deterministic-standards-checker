# python-kind: test
"""Tests of the rules in rules/layout_bytes.py."""

import unittest

from javacheck.rules import layout_bytes
from javacheck.sources import Source
from javacheck.syntax import parse

HEAD = b"class A {\n"
TAIL = b"}\n"


def judge(rule_class, data: bytes):
    """Judge bytes with one rule; give the outcome.

    Args:
        rule_class: The rule class.
        data: The data.

    Returns:
        The result.
    """
    return rule_class().check(Source("A.java", data, parse.parse(data)))


def spots(rule_class, data: bytes) -> list[tuple[int, int]]:
    """Give the (line, column) of each finding.

    Args:
        rule_class: The rule class.
        data: The data.

    Returns:
        The result.
    """
    outcome = judge(rule_class, data)
    return [(found.line, found.column) for found in outcome.findings]


class TheLay001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_bytes.Lay001, layout_bytes.RULES)

    def test_a_byte_order_mark_alone_fails_at_the_start(self):
        data = b"\xef\xbb\xbf" + HEAD + TAIL
        self.assertEqual(spots(layout_bytes.Lay001, data), [(1, 1)])

    def test_a_byte_order_mark_and_a_syntax_error_still_fail(self):
        data = b"\xef\xbb\xbfclass {{{\n"
        self.assertEqual(spots(layout_bytes.Lay001, data), [(1, 1)])

    def test_a_file_that_does_not_parse_and_is_clean_passes(self):
        outcome = judge(layout_bytes.Lay001, b"class {{{\n")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_a_late_invalid_byte_is_at_the_start(self):
        data = HEAD + b"// \xff\n" + TAIL
        self.assertEqual(spots(layout_bytes.Lay001, data), [(1, 1)])

    def test_a_bom_followed_by_an_invalid_byte_gives_one_finding(self):
        data = b"\xef\xbb\xbf\xff\n"
        self.assertEqual(spots(layout_bytes.Lay001, data), [(1, 1)])

    def test_an_empty_file_passes(self):
        outcome = judge(layout_bytes.Lay001, b"")
        self.assertEqual(outcome.findings, ())

    def test_a_truncated_sequence_fails(self):
        self.assertEqual(
            spots(layout_bytes.Lay001, HEAD + b"// \xe2\x80\n" + TAIL),
            [(1, 1)],
        )


class TheLay002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_bytes.Lay002, layout_bytes.RULES)

    def test_a_crlf_is_reported_at_its_cr(self):
        data = b"class A {\r\n}\n"
        self.assertEqual(spots(layout_bytes.Lay002, data), [(1, 10)])

    def test_a_lone_cr_is_reported_at_itself(self):
        data = b"class A {\r}\n"
        self.assertEqual(spots(layout_bytes.Lay002, data), [(1, 10)])

    def test_each_offending_line_gives_one_finding(self):
        data = b"class A {\r\n\r\n}\r"
        self.assertEqual(
            spots(layout_bytes.Lay002, data), [(1, 10), (2, 1), (3, 2)]
        )

    def test_a_byte_order_mark_is_not_counted_in_the_column(self):
        data = b"\xef\xbb\xbfclass A {\r\n}\n"
        self.assertEqual(spots(layout_bytes.Lay002, data), [(1, 10)])

    def test_a_cr_in_a_file_that_is_not_utf8_is_still_reported(self):
        data = b"// \xff\r\n}\n"
        self.assertEqual(spots(layout_bytes.Lay002, data), [(1, 5)])

    def test_a_file_with_lf_only_passes(self):
        outcome = judge(layout_bytes.Lay002, HEAD + TAIL)
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_a_file_that_does_not_parse_is_not_judged(self):
        outcome = judge(layout_bytes.Lay002, b"class {{{\r\n")
        self.assertFalse(outcome.applicable)


class TheLay006Rule(unittest.TestCase):
    def comment(self, middle: str) -> bytes:
        return HEAD + b"    // a" + middle.encode("utf-8") + b"b\n" + TAIL

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_bytes.Lay006, layout_bytes.RULES)

    def test_each_edge_of_the_bidirectional_ranges_fails(self):
        for code in (0x202A, 0x202E, 0x2066, 0x2069):
            with self.subTest(code=hex(code)):
                found = spots(layout_bytes.Lay006, self.comment(chr(code)))
                self.assertEqual(found, [(2, 9)])

    def test_the_characters_next_to_the_ranges_pass(self):
        for code in (0x2029, 0x202F, 0x2065, 0x206A, 0x200B):
            with self.subTest(code=hex(code)):
                self.assertEqual(
                    spots(layout_bytes.Lay006, self.comment(chr(code))), []
                )

    def test_each_edge_of_the_control_ranges(self):
        failing = (0x00, 0x08, 0x0B, 0x0C, 0x0E, 0x1F, 0x7F, 0x80, 0x9F)
        for code in failing:
            with self.subTest(code=hex(code)):
                found = spots(layout_bytes.Lay006, self.comment(chr(code)))
                self.assertEqual(found, [(2, 9)])

    def test_tab_space_and_no_break_space_pass(self):
        for code in (0x09, 0x20, 0xA0):
            with self.subTest(code=hex(code)):
                self.assertEqual(
                    spots(layout_bytes.Lay006, self.comment(chr(code))), []
                )

    def test_two_faults_on_one_line_give_two_findings(self):
        data = self.comment("\x07\u202e")
        self.assertEqual(spots(layout_bytes.Lay006, data), [(2, 9), (2, 10)])

    def test_a_control_character_in_a_file_that_does_not_parse_is_ignored(
        self,
    ):
        outcome = judge(layout_bytes.Lay006, b"class {{{ \x07\n")
        self.assertFalse(outcome.applicable)
