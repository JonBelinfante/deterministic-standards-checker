# python-kind: test
"""Tests of the rules in rules/layout_lines.py."""

import unittest

from javacheck.rules import layout_lines
from javacheck.sources import Source
from javacheck.syntax import parse

TAIL = "}\n"


def judge(rule_class, text: str):
    """Judge text with one rule; give the outcome.

    Args:
        rule_class: The rule class.
        text: The text.

    Returns:
        The result.
    """
    data = text.encode("utf-8")
    return rule_class().check(Source("A.java", data, parse.parse(data)))


def spots(rule_class, text: str) -> list[tuple[int, int]]:
    """Give the (line, column) of each finding.

    Args:
        rule_class: The rule class.
        text: The text.

    Returns:
        The result.
    """
    outcome = judge(rule_class, text)
    return [(found.line, found.column) for found in outcome.findings]


def wrap(*lines: str) -> str:
    """A class around the lines, so line 1 is `class A {`.

    Args:
        *lines: The lines.

    Returns:
        The result.
    """
    return "class A {\n" + "".join(f"{line}\n" for line in lines) + TAIL


class TheLay003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_lines.Lay003, layout_lines.RULES)

    def test_the_column_is_the_first_tab(self):
        text = wrap("    int a\t= 1;\t")
        self.assertEqual(spots(layout_lines.Lay003, text), [(2, 10)])

    def test_a_tab_after_a_crlf_is_on_its_own_line(self):
        text = "class A {\r\n\tint a;\r\n}\r\n"
        self.assertEqual(spots(layout_lines.Lay003, text), [(2, 1)])

    def test_a_file_with_no_tab_passes(self):
        outcome = judge(layout_lines.Lay003, wrap("int a;"))
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_a_form_feed_is_not_a_tab(self):
        self.assertEqual(spots(layout_lines.Lay003, wrap("// a\x0cb")), [])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        outcome = judge(layout_lines.Lay003, "class {{{\t\n")
        self.assertFalse(outcome.applicable)


class TheLay004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_lines.Lay004, layout_lines.RULES)

    def test_a_file_without_a_final_newline_fails_after_its_last_character(
        self,
    ):
        self.assertEqual(spots(layout_lines.Lay004, "class A {\n}"), [(2, 2)])

    def test_three_newlines_at_the_end_give_one_finding(self):
        self.assertEqual(
            spots(layout_lines.Lay004, "class A {\n}\n\n\n"), [(4, 1)]
        )

    def test_a_blank_line_inside_the_file_is_fine(self):
        self.assertEqual(spots(layout_lines.Lay004, "class A {\n\n}\n"), [])

    def test_a_file_of_one_newline_has_exactly_one(self):
        self.assertEqual(spots(layout_lines.Lay004, "\n"), [])

    def test_a_file_of_two_newlines_has_a_doubled_one(self):
        self.assertEqual(spots(layout_lines.Lay004, "\n\n"), [(2, 1)])

    def test_trailing_space_and_a_missing_newline_are_two_findings(self):
        self.assertEqual(
            spots(layout_lines.Lay004, "class A {\n}  "), [(2, 2), (2, 4)]
        )

    def test_a_final_cr_counts_as_a_newline(self):
        self.assertEqual(spots(layout_lines.Lay004, "class A {\r}\r"), [])

    def test_a_doubled_crlf_is_found(self):
        self.assertEqual(
            spots(layout_lines.Lay004, "class A {\r\n}\r\n\r\n"), [(3, 1)]
        )

    def test_a_space_only_last_line_with_a_newline_is_trailing_space(self):
        self.assertEqual(
            spots(layout_lines.Lay004, "class A {\n}\n  \n"), [(3, 1)]
        )

    def test_an_empty_file_passes_and_is_applicable(self):
        outcome = judge(layout_lines.Lay004, "")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_a_no_break_space_is_not_white_space(self):
        self.assertEqual(spots(layout_lines.Lay004, wrap("// a\u00a0")), [])


def long_line(length: int, prefix: str = "    // ") -> str:
    """Give the long line.

    Args:
        length: The length.
        prefix: The prefix.

    Returns:
        The result.
    """
    return prefix + "x" * (length - len(prefix))


class TheLay005Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(layout_lines.Lay005, layout_lines.RULES)

    def test_the_edge_is_100_characters(self):
        self.assertEqual(spots(layout_lines.Lay005, wrap(long_line(100))), [])
        self.assertEqual(
            spots(layout_lines.Lay005, wrap(long_line(101))), [(2, 101)]
        )

    def test_a_crlf_is_not_counted(self):
        text = "class A {\r\n" + long_line(100) + "\r\n}\r\n"
        self.assertEqual(spots(layout_lines.Lay005, text), [])

    def test_an_indented_package_or_import_word_in_code_is_exempt(self):
        line = "import " + "a." * 50 + "B;"
        text = line + "\nclass A {\n" + TAIL
        self.assertEqual(spots(layout_lines.Lay005, text), [])

    def test_a_package_line_after_a_comment_line_is_exempt(self):
        line = "package " + "a." * 50 + "b;"
        text = "// c\n" + line + "\nclass A {\n" + TAIL
        self.assertEqual(spots(layout_lines.Lay005, text), [])

    def test_text_block_content_is_exempt_and_the_delimiters_are_not(self):
        opening = '    String s = "' + "x" * 90 + '" + """'
        middle = "x" * 120
        closing = "    " + "y" * 100 + '""";'
        text = wrap(opening, middle, closing)
        self.assertEqual(
            spots(layout_lines.Lay005, text), [(2, 101), (4, 101)]
        )

    def test_the_url_scheme_is_matched_without_regard_to_case(self):
        line = "    // HTTPS://example.com/" + "x" * 90
        self.assertEqual(spots(layout_lines.Lay005, wrap(line)), [])

    def test_a_url_with_a_longer_scheme_word_is_not_exempt(self):
        line = "    // shttp://example.com/" + "x" * 90
        self.assertEqual(spots(layout_lines.Lay005, wrap(line)), [(2, 101)])

    def test_a_marker_with_two_urls_is_not_exempt(self):
        line = (
            "    // https://a.example/"
            + "x" * 40
            + " https://b.example/"
            + "y" * 40
        )
        self.assertEqual(spots(layout_lines.Lay005, wrap(line)), [(2, 101)])

    def test_a_file_that_does_not_parse_is_not_judged(self):
        outcome = judge(layout_lines.Lay005, "int " + "x" * 150 + " {{{\n")
        self.assertFalse(outcome.applicable)
