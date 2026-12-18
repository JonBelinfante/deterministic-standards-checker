# python-kind: test
"""Tests of the rules in rules/dialect.py."""

import unittest

from markdowncheck.rules import base, dialect
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

NOT_UTF8 = b"\xff\n"


def _outcome(rule: base.Rule, data: bytes) -> base.Outcome:
    return rule.check(Source("a.md", data, parse.parse(data)))


def _places(rule: base.Rule, text: str) -> list[tuple[int, int]]:
    outcome = _outcome(rule, text.encode("utf-8"))
    return [(found.line, found.column) for found in outcome.findings]


class TheDialect001Rule(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect001()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(dialect.Dialect001, dialect.RULES)

    def test_it_does_not_apply_to_a_file_with_no_heading(self):
        outcome = _outcome(self.rule, b"Text.\n\n---\n")
        self.assertFalse(outcome.applicable)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_atx_heading_alone_applies_and_has_no_finding(self):
        self.assertEqual(_outcome(self.rule, b"## A ##\n"), base.Outcome(True))

    def test_an_empty_atx_heading_passes(self):
        self.assertEqual(_places(self.rule, "#\n"), [])

    def test_an_underline_longer_than_the_text_is_reported(self):
        self.assertEqual(_places(self.rule, "A\n" + "=" * 80 + "\n"), [(1, 1)])

    def test_text_after_definitions_is_reported_at_its_own_line(self):
        text = "[a]: /a\nTitle\n=====\n"
        self.assertEqual(_places(self.rule, text), [(2, 1)])

    def test_a_setext_heading_in_nested_containers_is_reported(self):
        self.assertEqual(_places(self.rule, "> - A\n>   ---\n"), [(1, 5)])

    def test_a_lazy_line_is_no_underline(self):
        self.assertEqual(_places(self.rule, "> A\n===\n"), [])


class TheDialect002Rule(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect002()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(dialect.Dialect002, dialect.RULES)

    def test_it_does_not_apply_to_a_file_with_no_code_block(self):
        outcome = _outcome(self.rule, b"Text with `code`.\n")
        self.assertFalse(outcome.applicable)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_a_long_backtick_fence_with_no_language_passes(self):
        outcome = _outcome(self.rule, b"`````\ncode\n`````\n")
        self.assertEqual(outcome, base.Outcome(True))

    def test_a_long_tilde_fence_is_reported(self):
        self.assertEqual(_places(self.rule, "~~~~~\nx\n~~~~~\n"), [(1, 1)])

    def test_an_empty_tilde_fence_is_reported(self):
        self.assertEqual(_places(self.rule, "~~~\n~~~\n"), [(1, 1)])

    def test_a_tilde_fence_in_a_block_quote_is_reported(self):
        self.assertEqual(_places(self.rule, "> ~~~\n> x\n> ~~~\n"), [(1, 3)])

    def test_an_indented_block_is_named_as_one(self):
        outcome = _outcome(self.rule, b"    code\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["an indented code block"],
        )

    def test_each_fault_is_named_for_what_it_is(self):
        outcome = _outcome(self.rule, b"    code\n\n~~~\nx\n~~~\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["an indented code block", "a code block fenced with tildes"],
        )

    def test_backticks_inside_a_tilde_fence_are_content(self):
        self.assertEqual(_places(self.rule, "~~~\n```\n~~~\n"), [(1, 1)])


class TheDialect003Rule(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect003()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(dialect.Dialect003, dialect.RULES)

    def test_it_does_not_apply_to_a_file_with_no_html(self):
        outcome = _outcome(self.rule, b"See <https://example.com>.\n")
        self.assertFalse(outcome.applicable)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_a_processing_instruction_inline_is_reported(self):
        self.assertEqual(_places(self.rule, "a <?php x ?> b\n"), [(1, 3)])

    def test_a_cdata_section_inline_is_reported(self):
        self.assertEqual(_places(self.rule, "a <![CDATA[x]]> b\n"), [(1, 3)])

    def test_a_declaration_block_is_reported(self):
        self.assertEqual(_places(self.rule, "<!DOCTYPE html>\n"), [(1, 1)])

    def test_html_in_a_heading_is_reported(self):
        self.assertEqual(_places(self.rule, "# A <br>\n"), [(1, 5)])

    def test_html_in_the_text_of_a_link_is_reported(self):
        places = _places(self.rule, "[<b>a</b>](/x)\n")
        self.assertEqual(places, [(1, 2), (1, 6)])

    def test_a_tag_over_two_lines_is_one_finding(self):
        places = _places(self.rule, 'a <span\nclass="x"> b\n')
        self.assertEqual(places, [(1, 3)])

    def test_something_that_only_looks_like_a_tag_passes(self):
        self.assertEqual(_places(self.rule, "a <33> b and <- c\n"), [])

    def test_an_html_block_is_named_as_one(self):
        outcome = _outcome(self.rule, b"<div>\n")
        self.assertEqual(
            [found.detail for found in outcome.findings], ["an HTML block"]
        )

    def test_inline_html_is_named_as_such(self):
        outcome = _outcome(self.rule, b"a <b>\n")
        self.assertEqual(
            [found.detail for found in outcome.findings], ["inline HTML"]
        )

    def test_a_block_and_inline_html_are_named_apart(self):
        outcome = _outcome(self.rule, b"<div>\n\na <b> c\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["an HTML block", "inline HTML"],
        )


class TheDialect004Rule(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect004()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(dialect.Dialect004, dialect.RULES)

    def test_it_does_not_apply_to_a_file_with_no_definition(self):
        outcome = _outcome(self.rule, b"See [a][b] and [c](/d).\n")
        self.assertFalse(outcome.applicable)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_a_definition_that_nothing_uses_is_reported(self):
        self.assertEqual(_places(self.rule, "Text.\n\n[a]: /a\n"), [(3, 1)])

    def test_a_second_definition_of_one_label_is_reported(self):
        places = _places(self.rule, "[a]: /a\n[A]: /b\n")
        self.assertEqual(places, [(1, 1), (2, 1)])

    def test_a_definition_in_a_list_item_is_reported(self):
        self.assertEqual(_places(self.rule, "- [a]: /a\n"), [(1, 3)])

    def test_an_empty_destination_in_angle_brackets_is_a_definition(self):
        self.assertEqual(_places(self.rule, "[a]: <>\n"), [(1, 1)])

    def test_a_label_of_spaces_makes_no_definition(self):
        self.assertEqual(_places(self.rule, "[ ]: /a\n"), [])

    def test_a_definition_before_a_setext_heading_is_reported(self):
        self.assertEqual(_places(self.rule, "[a]: /a\nA\n=\n"), [(1, 1)])


class TheDialect005Rule(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect005()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(dialect.Dialect005, dialect.RULES)

    def test_it_does_not_apply_to_a_file_with_no_paragraph(self):
        outcome = _outcome(self.rule, b"# Title\n\n```text\na|b\n-|-\n```\n")
        self.assertFalse(outcome.applicable)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_a_paragraph_with_no_table_applies_and_has_no_finding(self):
        self.assertEqual(_outcome(self.rule, b"Text.\n"), base.Outcome(True))

    def test_a_delimiter_row_with_no_line_before_it_is_no_table(self):
        self.assertEqual(_places(self.rule, "|---|---|\n"), [])

    def test_a_paragraph_holds_at_most_one_table(self):
        text = "a | b\n--|--\nc | d\n--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_later_row_can_match_after_one_that_does_not(self):
        text = "a | b\n--|--|--\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(2, 1)])

    def test_an_indented_header_row_is_reported_after_its_indentation(self):
        self.assertEqual(_places(self.rule, "  a | b\n  --|--\n"), [(1, 3)])

    def test_padding_outside_the_outer_pipes_is_not_a_cell(self):
        text = "| a | b |  \n  |---|---|  \nmore\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_two_pipes_at_the_end_leave_an_empty_cell(self):
        self.assertEqual(_places(self.rule, "a | b\n--|--||\n"), [])

    def test_an_empty_cell_in_the_middle_is_no_delimiter_row(self):
        self.assertEqual(_places(self.rule, "a | | b\n--||--\n"), [])

    def test_a_pipe_alone_is_no_delimiter_row(self):
        self.assertEqual(_places(self.rule, "a\n|\n"), [])

    def test_two_colons_at_one_end_are_no_delimiter_cell(self):
        self.assertEqual(_places(self.rule, "a | b\n::--|--\n"), [])

    def test_text_in_a_cell_makes_it_no_delimiter_row(self):
        self.assertEqual(_places(self.rule, "a | b\n--|-x-\n"), [])


class TheSeparatorsOfAHeaderRow(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect005()

    def test_an_escaped_pipe_at_the_end_is_not_an_outer_pipe(self):
        self.assertEqual(_places(self.rule, "a \\|\n|---|\n"), [(1, 1)])

    def test_a_pipe_after_two_backslashes_is_escaped(self):
        self.assertEqual(_places(self.rule, "a \\\\| b\n--|--\n"), [])

    def test_a_pipe_after_three_backslashes_is_escaped(self):
        self.assertEqual(_places(self.rule, "a \\\\\\| b\n--|--\n"), [])

    def test_a_pipe_after_an_escaped_one_still_separates(self):
        text = "a \\\\| b | c\n--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_pipe_inside_a_code_span_separates(self):
        text = "`a | b` | c\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_code_span_that_does_not_start_the_header_row_separates(self):
        text = "a `b | c` | d\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_an_escaped_pipe_inside_a_code_span_is_escaped(self):
        text = "a `x \\| y` | c\n--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_pipe_in_emphasis_separates(self):
        text = "*a | b* | c\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_header_row_that_starts_with_an_escaped_pipe_has_cells(self):
        self.assertEqual(_places(self.rule, "\\|a|b\n-|-\n"), [(1, 1)])

    def test_a_second_line_with_no_pipe_is_no_delimiter_row(self):
        self.assertEqual(_places(self.rule, "one\ntwo\n"), [])

    def test_two_lines_with_no_pipe_make_no_table(self):
        self.assertEqual(_places(self.rule, "alpha\nbeta\n"), [])

    def test_a_line_of_dashes_and_a_colon_with_no_pipe_is_no_table(self):
        for second in (":-", "-:"):
            with self.subTest(second=second):
                self.assertEqual(_places(self.rule, f"a\n{second}\n"), [])

    def test_a_delimiter_shaped_line_with_no_pipe_is_no_delimiter_row(self):
        self.assertEqual(_places(self.rule, "one\n:-:\n"), [])


class TheBackticksOfAHeaderRow(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect005()

    def test_a_pipe_between_escaped_backticks_separates(self):
        text = "\\`a | b\\` | c\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_pipe_after_an_unclosed_backtick_separates(self):
        self.assertEqual(_places(self.rule, "`a | b\n--|--\n"), [(1, 1)])

    def test_a_code_span_that_ends_on_the_header_row_still_separates(self):
        text = "`one\ntwo | b` | c\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(2, 1)])

    def test_a_code_span_that_starts_on_the_header_row_still_separates(self):
        text = "a | `b | c\nd` e\n\na | `b | c\n--|--|--\nd` e\n"
        self.assertEqual(_places(self.rule, text), [(4, 1)])

    def test_a_code_span_in_a_link_still_separates(self):
        text = "[`a | b`](/x) | c\n--|--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_a_pipe_in_a_link_destination_separates(self):
        text = "[a](/x|y)\n--|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])


class TheLinesOfATable(unittest.TestCase):
    def setUp(self):
        self.rule = dialect.Dialect005()

    def test_a_table_in_nested_containers_is_reported(self):
        text = "> - a | b\n>   --|--\n"
        self.assertEqual(_places(self.rule, text), [(1, 5)])

    def test_a_lazy_line_of_the_paragraph_is_a_delimiter_row(self):
        self.assertEqual(_places(self.rule, "> a | b\n--|--\n"), [(1, 3)])

    def test_an_indented_line_of_the_paragraph_is_a_delimiter_row(self):
        self.assertEqual(_places(self.rule, "a | b\n    --|--\n"), [(1, 1)])

    def test_the_lines_of_a_setext_heading_are_no_paragraph(self):
        self.assertEqual(_places(self.rule, "a | b\n--|--\n===\n"), [])

    def test_a_definition_is_not_a_header_row(self):
        self.assertEqual(_places(self.rule, "[a]: /x|y\n--|--\n"), [])

    def test_the_finding_names_the_construct_and_no_text_of_the_file(self):
        outcome = _outcome(self.rule, b"secret | value\n--|--\n")
        self.assertEqual(outcome.findings, (base.Finding(1, 1, "a table"),))
