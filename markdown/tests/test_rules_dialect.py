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

    def test_front_matter_is_no_heading(self):
        text = "---\ntitle: A\n---\n\n# A\n"
        self.assertEqual(_places(self.rule, text), [])

    def test_a_setext_heading_after_front_matter_is_reported_at_its_line(self):
        text = "---\ntitle: A\n---\nA\n=\n"
        self.assertEqual(_places(self.rule, text), [(4, 1)])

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


class TheDialect003Markers(unittest.TestCase):
    """The four markers that are no HTML, and what is not a marker."""

    def setUp(self):
        self.rule = dialect.Dialect003()

    def test_the_two_toc_markers_alone_on_their_lines_pass(self):
        text = "<!-- toc -->\n\n- [A](#a)\n\n<!-- tocstop -->\n"
        self.assertEqual(_places(self.rule, text), [])

    def test_a_marker_spelt_another_way_is_reported(self):
        for marker in ("<!-- TOC -->", "<!--toc-->", "<!-- toc  -->"):
            with self.subTest(marker=marker):
                places = _places(self.rule, marker + "\n")
                self.assertEqual(places, [(1, 1)])

    def test_a_marker_with_text_after_it_is_reported(self):
        self.assertEqual(_places(self.rule, "<!-- toc --> A\n"), [(1, 1)])

    def test_an_indented_marker_is_reported(self):
        self.assertEqual(_places(self.rule, " <!-- toc -->\n"), [(1, 2)])

    def test_a_marker_in_a_block_quote_is_reported(self):
        self.assertEqual(_places(self.rule, "> <!-- toc -->\n"), [(1, 3)])

    def test_a_marker_in_a_paragraph_is_inline_html(self):
        self.assertEqual(_places(self.rule, "A <!-- toc -->\n"), [(1, 3)])

    def test_a_marker_that_runs_on_to_a_second_line_is_reported(self):
        text = "<!-- toc\n-->\n"
        self.assertEqual(_places(self.rule, text), [(1, 1)])

    def test_the_rules_markers_with_a_capital_name_pass(self):
        for name in ("STRUCT", "STX-EXEC", "A"):
            with self.subTest(name=name):
                begin = f"<!-- rules:begin {name} -->"
                text = f"{begin}\n<!-- rules:end {name} -->\n"
                self.assertEqual(_places(self.rule, text), [])

    def test_a_rules_marker_with_another_name_is_reported(self):
        for marker in (
            "<!-- rules:begin struct -->",
            "<!-- rules:begin -->",
            "<!-- rules:begin  -->",
            "<!-- rules:begin A B -->",
            "<!-- rules:begin A1 -->",
            "<!-- rules:start A -->",
            "<!--rules:end A -->",
        ):
            with self.subTest(marker=marker):
                self.assertEqual(_places(self.rule, marker + "\n"), [(1, 1)])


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
