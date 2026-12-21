# python-kind: test
"""Tests of the rules in rules/body.py.

The golden samples are the specification. These add the edges: nesting,
boundaries, look-alikes and the files where a rule has nothing to check.
"""

import unittest

from markdowncheck.rules import base, body
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

DEPTH = 10_000
NOT_UTF8 = b"```\nx\n```\n\n* a\n\n![](a.png) https://example.com \xff\n"


def _outcome(rule: base.Rule, data: bytes) -> base.Outcome:
    return rule.check(Source("a.md", data, parse.parse(data)))


class _RuleTest(unittest.TestCase):
    rule: base.Rule

    def _places(self, text: str) -> list[tuple[int, int]]:
        outcome = _outcome(self.rule, text.encode())
        self.assertTrue(outcome.applicable)
        return [(found.line, found.column) for found in outcome.findings]

    def _assert_not_applicable(self, text: str) -> None:
        outcome = _outcome(self.rule, text.encode())
        self.assertEqual(outcome, base.Outcome())


class TheBody001Rule(_RuleTest):
    """Code blocks and whether they name a language."""

    rule = body.Body001()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(body.Body001, body.RULES)

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_empty_file_has_nothing_to_check(self):
        self._assert_not_applicable("")

    def test_a_paragraph_and_a_code_span_are_no_fence(self):
        self._assert_not_applicable("Run ```x``` now.\n")

    def test_an_indented_code_block_has_nothing_to_check(self):
        self._assert_not_applicable("Text.\n\n    code\n")

    def test_two_backticks_open_no_fence(self):
        self._assert_not_applicable("``\nx\n``\n")

    def test_an_info_string_of_a_tab_has_no_first_word(self):
        self.assertEqual(self._places("```\t\nx\n```\n"), [(1, 1)])

    def test_one_character_is_a_first_word(self):
        self.assertEqual(self._places("```c\nx\n```\n"), [])

    def test_words_after_the_first_change_nothing(self):
        self.assertEqual(self._places("```bash title here\nx\n```\n"), [])

    def test_a_fence_in_a_quote_in_a_list_is_judged(self):
        text = "- > ```\n  > x\n  > ```\n"
        self.assertEqual(self._places(text), [(1, 5)])

    def test_an_empty_unclosed_fence_is_judged(self):
        self.assertEqual(self._places("Text.\n\n```"), [(3, 1)])

    def test_crlf_endings_leave_no_word_on_the_fence(self):
        self.assertEqual(self._places("```\r\nx\r\n```\r\n"), [(1, 1)])

    def test_the_detail_names_the_fault(self):
        outcome = _outcome(self.rule, b"```\nsecret\n```\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["the fenced code block does not name its language"],
        )


class TheBody002Rule(_RuleTest):
    """Lists and the marker of their items."""

    rule = body.Body002()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(body.Body002, body.RULES)

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_empty_file_has_nothing_to_check(self):
        self._assert_not_applicable("")

    def test_an_ordered_list_alone_has_nothing_to_check(self):
        self._assert_not_applicable("1) one\n2) two\n")

    def test_a_star_with_no_space_is_no_marker(self):
        self._assert_not_applicable("*one\n+two\n")

    def test_a_plus_in_indented_code_is_no_marker(self):
        self._assert_not_applicable("Text.\n\n    + one\n")

    def test_an_empty_item_is_a_list(self):
        self.assertEqual(self._places("*\n"), [(1, 1)])

    def test_each_list_gives_one_finding(self):
        text = "* one\n* two\n\nText.\n\n+ three\n+ four\n"
        self.assertEqual(self._places(text), [(1, 1), (6, 1)])

    def test_a_dash_list_in_a_star_list_passes_on_its_own(self):
        self.assertEqual(self._places("* one\n  - two\n"), [(1, 1)])

    def test_two_lists_on_one_line_are_each_judged(self):
        self.assertEqual(self._places("* + one\n"), [(1, 1), (1, 3)])

    def test_an_indented_marker_is_reported_at_the_marker(self):
        self.assertEqual(self._places("   + one\n"), [(1, 4)])

    def test_the_detail_names_the_fault(self):
        outcome = _outcome(self.rule, b"* secret\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["the bullet list is not marked with `-`"],
        )


class TheBody003Rule(_RuleTest):
    """Images, and the files where the rule does not apply."""

    rule = body.Body003()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(body.Body003, body.RULES)

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_empty_file_has_nothing_to_check(self):
        self._assert_not_applicable("")

    def test_a_link_with_no_text_is_no_image(self):
        self._assert_not_applicable("[](flow.png)\n")

    def test_an_image_in_a_fence_is_no_image(self):
        self._assert_not_applicable("```text\n![](flow.png)\n```\n")

    def test_html_images_are_no_images(self):
        self._assert_not_applicable('<img src="a.png" alt="">\n')



class TheBody003AlternativeText(_RuleTest):
    """What is blank and what is not, at the edges."""

    rule = body.Body003()

    def test_a_no_break_space_is_alternative_text(self):
        self.assertEqual(self._places("![\u00a0](a.png)\n"), [])

    def test_an_entity_is_judged_as_written(self):
        self.assertEqual(self._places("![&#32;](a.png)\n"), [])

    def test_a_lone_cr_is_an_ordinary_character(self):
        self.assertEqual(self._places("![\r](a.png)\n"), [])

    def test_a_crlf_line_ending_is_blank(self):
        self.assertEqual(self._places("![\r\n](a.png)\n"), [(1, 1)])

    def test_a_line_ending_in_a_quote_is_blank_without_the_marker(self):
        self.assertEqual(self._places("> ![\n> ](a.png)\n"), [(1, 3)])

    def test_only_the_inner_of_two_nested_images_is_blank(self):
        self.assertEqual(self._places("![![](a.png)](b.png)\n"), [(1, 3)])

    def test_a_full_reference_image_with_alternative_text_passes(self):
        text = "![Logo][mark]\n\n[mark]: a.png\n"
        self.assertEqual(self._places(text), [])

    def test_a_blank_image_on_a_later_line_is_placed_there(self):
        self.assertEqual(self._places("Text\nand ![ ](a.png).\n"), [(2, 5)])

    def test_images_nested_very_deep_are_judged(self):
        text = "![" * DEPTH + "](a)" + "](a)" * (DEPTH - 1) + "\n"
        self.assertEqual(self._places(text), [(1, 2 * DEPTH - 1)])

    def test_the_detail_names_the_fault(self):
        outcome = _outcome(self.rule, b"![](secret.png)\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["the image has no alternative text"],
        )


class TheBody004Rule(_RuleTest):
    """Text with no URL, and the files with no text."""

    rule = body.Body004()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(body.Body004, body.RULES)

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_empty_file_has_nothing_to_check(self):
        self._assert_not_applicable("")

    def test_a_fence_alone_has_nothing_to_check(self):
        self._assert_not_applicable("```text\nhttps://example.com\n```\n")

    def test_a_heading_with_no_text_has_nothing_to_check(self):
        self._assert_not_applicable("##\n")

    def test_a_paragraph_that_is_one_autolink_has_nothing_to_check(self):
        self._assert_not_applicable("<https://example.com>\n")

    def test_text_with_no_url_passes(self):
        self.assertEqual(self._places("Plain words.\n"), [])



class TheBody004Search(_RuleTest):
    """What is found as a bare URL in a run of text."""

    rule = body.Body004()

    def test_mixed_case_is_a_bare_url(self):
        self.assertEqual(self._places("at hTtPs://example.com\n"), [(1, 4)])

    def test_a_scheme_split_over_two_lines_passes(self):
        self.assertEqual(self._places("https:\n//example.com\n"), [])

    def test_a_scheme_split_by_a_code_span_passes(self):
        self.assertEqual(self._places("https:`x`//example.com\n"), [])

    def test_a_letter_that_folds_only_in_unicode_is_no_scheme(self):
        self.assertEqual(self._places("http\u017f://example.com\n"), [])

    def test_two_schemes_with_nothing_between_are_two_findings(self):
        self.assertEqual(self._places("http://https://\n"), [(1, 1), (1, 8)])

    def test_findings_of_both_schemes_come_in_order_of_column(self):
        text = "https://a.example and http://b.example\n"
        self.assertEqual(self._places(text), [(1, 1), (1, 23)])



class TheBody004Positions(_RuleTest):
    """Which text is judged, and where a bare URL is reported."""

    rule = body.Body004()

    def test_a_url_in_the_text_of_a_reference_link_is_inside_the_link(self):
        text = "See [at https://example.com][a].\n\n[a]: a.md\n"
        self.assertEqual(self._places(text), [])

    def test_a_url_after_a_link_is_text(self):
        text = "See [docs](a.md) or https://example.com\n"
        self.assertEqual(self._places(text), [(1, 21)])

    def test_a_url_on_a_continuation_line_of_a_quote_is_placed(self):
        text = "> See\n> https://example.com\n"
        self.assertEqual(self._places(text), [(2, 3)])

    def test_a_url_in_a_setext_heading_is_text(self):
        text = "At http://example.com\n=====\n"
        self.assertEqual(self._places(text), [(1, 4)])

    def test_columns_count_code_points(self):
        text = "\u00e9t\u00e9 https://example.com\n"
        self.assertEqual(self._places(text), [(1, 5)])

    def test_a_url_in_a_block_under_deep_quotes_is_placed(self):
        text = ">" * DEPTH + "https://example.com\n"
        self.assertEqual(self._places(text), [(1, DEPTH + 1)])

    def test_the_detail_names_the_fault_and_no_value(self):
        outcome = _outcome(self.rule, b"See https://secret.example\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            ["a bare URL stands outside a link, an autolink and a code span"],
        )


class TheBody004RuleOnEmails(_RuleTest):
    """A bare email address is found beside a bare URL."""

    rule = body.Body004()

    def test_an_address_is_reported_at_the_first_character_of_its_name(self):
        self.assertEqual(self._places("Mail jon@example.com\n"), [(1, 6)])

    def test_an_address_and_a_url_come_in_order_of_column(self):
        text = "a@b.cc and https://example.com and d@e.ff\n"
        self.assertEqual(self._places(text), [(1, 1), (1, 12), (1, 36)])

    def test_columns_count_code_points(self):
        text = "\u00e9t\u00e9 jon@example.com\n"
        self.assertEqual(self._places(text), [(1, 5)])

    def test_an_address_in_the_text_of_a_link_is_inside_the_link(self):
        self._assert_not_applicable("[jon@example.com](https://example.com)\n")

    def test_an_address_in_a_url_is_one_finding_for_the_url(self):
        self.assertEqual(self._places("https://jon@example.com/x\n"), [(1, 1)])

    def test_a_paragraph_that_is_one_email_autolink_has_nothing_to_check(self):
        self._assert_not_applicable("<jon@example.com>\n")

    def test_the_detail_names_the_fault_and_no_value(self):
        outcome = _outcome(self.rule, b"Mail jon@example.com\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            [
                "a bare email address stands outside a link, an autolink "
                "and a code span"
            ],
        )


class TheBody005Rule(_RuleTest):
    """A table needs a blank line before it and after it."""

    rule = body.Body005()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(body.Body005, body.RULES)

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        self.assertEqual(_outcome(self.rule, NOT_UTF8), base.Outcome())

    def test_an_empty_file_has_nothing_to_check(self):
        self._assert_not_applicable("")

    def test_a_file_with_no_table_has_nothing_to_check(self):
        self._assert_not_applicable("a | b\n\ntext\n")

    def test_a_table_with_blank_lines_around_it_passes(self):
        self.assertEqual(self._places("a\n\n| a |\n| - |\n\nb\n"), [])

    def test_the_two_faults_of_a_table_are_two_findings(self):
        text = "a\n| a |\n| - |\n| 1 |\n- b\n"
        self.assertEqual(self._places(text), [(2, 1), (4, 1)])

    def test_a_table_that_begins_the_file_needs_no_blank_line_before(self):
        self.assertEqual(self._places("| a |\n| - |\n"), [])

    def test_a_table_after_front_matter_begins_the_file(self):
        text = "---\na: 1\n---\n| a |\n| - |\n"
        self.assertEqual(self._places(text), [])

    def test_a_table_on_the_second_line_after_text_is_a_fault(self):
        self.assertEqual(self._places("a\n| a |\n| - |\n"), [(2, 1)])

    def test_the_detail_says_which_blank_line_is_missing(self):
        outcome = _outcome(self.rule, b"a\n| a |\n| - |\n- b\n")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            [
                "the table has no blank line before it",
                "the table has no blank line after it",
            ],
        )

    def test_a_table_deep_in_quotes_is_placed(self):
        text = "> > a\n> > | a |\n> > | - |\n"
        self.assertEqual(self._places(text), [(2, 5)])
