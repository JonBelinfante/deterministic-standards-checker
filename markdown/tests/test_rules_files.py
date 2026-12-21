# python-kind: test
"""Tests of the rules in rules/files.py."""

import unittest

from markdowncheck.rules import base, files
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

BOM = b"\xef\xbb\xbf"
NOT_UTF8 = b"caf\xe9\n"


def _outcome(rule: base.Rule, data: bytes) -> base.Outcome:
    return rule.check(Source("a.md", data, parse.parse(data)))


def _places(rule: base.Rule, data: bytes) -> list[tuple[int, int]]:
    outcome = _outcome(rule, data)
    return [(found.line, found.column) for found in outcome.findings]


class TheFile001Rule(unittest.TestCase):
    def setUp(self):
        self.rule = files.File001()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(files.File001, files.RULES)

    def test_it_judges_a_file_that_is_not_utf8(self):
        self.assertTrue(_outcome(self.rule, NOT_UTF8).applicable)
        self.assertEqual(_places(self.rule, NOT_UTF8), [(1, 1)])

    def test_an_empty_file_is_judged_and_passes(self):
        self.assertEqual(_outcome(self.rule, b""), base.Outcome(True))

    def test_the_other_faults_of_a_file_are_not_its_business(self):
        self.assertEqual(_places(self.rule, b"a\t \r\n\n\nb"), [])

    def test_a_mark_after_the_first_character_passes(self):
        self.assertEqual(_places(self.rule, b"\n" + BOM + b"a\n"), [])

    def test_the_first_two_bytes_of_a_mark_are_not_utf8(self):
        self.assertEqual(_places(self.rule, BOM[:2]), [(1, 1)])

    def test_the_last_code_point_is_utf8(self):
        self.assertEqual(_places(self.rule, b"\xf4\x8f\xbf\xbf\n"), [])

    def test_a_code_point_past_the_last_is_not_utf8(self):
        self.assertEqual(_places(self.rule, b"\xf4\x90\x80\x80\n"), [(1, 1)])

    def test_an_overlong_sequence_is_not_utf8(self):
        self.assertEqual(_places(self.rule, b"\xc0\xaf\n"), [(1, 1)])

    def test_the_detail_names_each_fault(self):
        cases = {
            BOM + b"a\n": "the file starts with a byte order mark",
            NOT_UTF8: "the file is not UTF-8",
            BOM + NOT_UTF8: (
                "the file starts with a byte order mark and is not UTF-8"
            ),
        }
        for data, detail in cases.items():
            with self.subTest(detail=detail):
                (found,) = _outcome(self.rule, data).findings
                self.assertEqual(found.detail, detail)


class TheFile002Rule(unittest.TestCase):
    def setUp(self):
        self.rule = files.File002()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(files.File002, files.RULES)

    def test_it_judges_a_file_that_is_not_utf8(self):
        self.assertTrue(_outcome(self.rule, NOT_UTF8).applicable)
        self.assertEqual(_places(self.rule, b"\xff\na\r\n"), [(2, 2)])

    def test_an_empty_file_is_judged_and_passes(self):
        self.assertEqual(_outcome(self.rule, b""), base.Outcome(True))

    def test_a_later_cr_is_not_reported(self):
        self.assertEqual(_places(self.rule, b"a\rb\r\nc\r"), [(1, 2)])

    def test_two_crs_before_one_lf_are_reported_at_the_first(self):
        self.assertEqual(_places(self.rule, b"ab\r\r\n"), [(1, 3)])

    def test_a_cr_in_a_code_span_counts(self):
        self.assertEqual(_places(self.rule, b"Run `a\rb`.\n"), [(1, 7)])

    def test_a_tab_is_one_column(self):
        self.assertEqual(_places(self.rule, b"a\tb\r\n"), [(1, 4)])

    def test_a_character_outside_the_basic_plane_is_one_column(self):
        data = "\U0001f600\r\n".encode()
        self.assertEqual(_places(self.rule, data), [(1, 2)])

    def test_other_line_separators_are_not_a_cr(self):
        data = "a b\u0085c\fd\n".encode()
        self.assertEqual(_places(self.rule, data), [])


class TheFile003Rule(unittest.TestCase):
    def setUp(self):
        self.rule = files.File003()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(files.File003, files.RULES)

    def test_it_is_not_applicable_to_a_file_that_is_not_utf8(self):
        outcome = _outcome(self.rule, b"caf\xe9\tx\n")
        self.assertEqual(outcome, base.Outcome())

    def test_an_empty_file_has_no_tab(self):
        self.assertEqual(_places(self.rule, b""), [])

    def test_a_backslash_t_and_a_reference_to_a_tab_are_not_tabs(self):
        self.assertEqual(_places(self.rule, b"a \\t b &Tab; &#9; c\n"), [])

    def test_a_tab_in_a_heading_is_reported(self):
        self.assertEqual(_places(self.rule, b"# a\tb\n"), [(1, 4)])

    def test_a_tab_in_a_link_definition_is_reported(self):
        self.assertEqual(_places(self.rule, b"[a]:\t/b\n"), [(1, 5)])

    def test_a_tab_in_a_lazy_line_is_reported(self):
        self.assertEqual(_places(self.rule, b"> a\nb\tc\n"), [(2, 2)])

    def test_a_tab_on_the_last_line_with_no_newline_is_reported(self):
        self.assertEqual(_places(self.rule, b"a\nb\t"), [(2, 2)])


class TheFile003RuleAroundAFence(unittest.TestCase):
    def setUp(self):
        self.rule = files.File003()

    def test_every_tab_in_the_content_of_a_fence_passes(self):
        data = b"```\n\t\ta\tb\t\n\t\n```\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_fence_with_no_content_hides_no_tab(self):
        data = b"```\n```\na\tb\n"
        self.assertEqual(_places(self.rule, data), [(3, 2)])

    def test_a_split_tab_on_a_blank_line_of_a_fence_is_reported(self):
        data = b"- ```\n\t\n  ```\n"
        self.assertEqual(_places(self.rule, data), [(2, 1)])

    def test_a_split_tab_is_reported_once_with_the_tabs_after_it(self):
        data = b"- ```\n\t\tx\n  ```\n"
        self.assertEqual(_places(self.rule, data), [(2, 1)])

    def test_a_tab_in_a_fence_in_two_block_quotes_passes(self):
        data = b"> > ```\n> > \tx\n> > ```\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_tab_between_two_quote_markers_is_reported(self):
        data = b"> > ```\n>\t> x\n> > ```\n"
        self.assertEqual(_places(self.rule, data), [(2, 2)])

    def test_a_tab_in_a_fence_in_a_list_in_a_quote_passes(self):
        data = b"> - ```\n>   a\tb\n>   ```\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_fence_left_open_ends_with_its_block_quote(self):
        data = b"> ```\n> \tx\n\na\tb\n"
        self.assertEqual(_places(self.rule, data), [(4, 2)])

    def test_tildes_do_not_close_a_fence_of_backticks(self):
        data = b"```\n~~~\n\tx\n```\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_crlf_file_is_judged_as_its_lf_copy(self):
        data = b"```\r\n\tx\r\n```\r\na\tb\r\n"
        self.assertEqual(_places(self.rule, data), [(4, 2)])

    def test_the_detail_does_not_quote_the_line(self):
        (found,) = _outcome(self.rule, b"secret\tvalue\n").findings
        self.assertEqual(
            found.detail, "a tab outside the content of a fenced code block"
        )


class TheFile004Rule(unittest.TestCase):
    def setUp(self):
        self.rule = files.File004()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(files.File004, files.RULES)

    def test_it_is_not_applicable_to_a_file_that_is_not_utf8(self):
        outcome = _outcome(self.rule, b"caf\xe9 ")
        self.assertEqual(outcome, base.Outcome())

    def test_an_empty_file_is_judged_and_passes(self):
        self.assertEqual(_outcome(self.rule, b""), base.Outcome(True))

    def test_other_white_space_is_not_trailing(self):
        for character in ("\f", "\v", " ", " ", "　"):
            data = f"a{character}\n".encode()
            with self.subTest(data=data):
                self.assertEqual(_places(self.rule, data), [])

    def test_a_last_line_of_other_white_space_is_not_blank(self):
        self.assertEqual(_places(self.rule, b"a\n\f\n"), [])

    def test_a_space_inside_a_line_passes(self):
        self.assertEqual(_places(self.rule, b"a \t b\n"), [])

    def test_a_lone_cr_is_a_character_of_its_line(self):
        self.assertEqual(_places(self.rule, b"a\rb\n"), [])

    def test_a_space_after_a_lone_cr_is_trailing(self):
        self.assertEqual(_places(self.rule, b"a\r \n"), [(1, 3)])

    def test_a_space_before_a_lone_cr_is_not_trailing(self):
        self.assertEqual(_places(self.rule, b"a \rb\n"), [])


class TheFile004RuleAtTheEndOfAFile(unittest.TestCase):
    def setUp(self):
        self.rule = files.File004()

    def test_a_file_that_ends_in_a_cr_has_no_final_newline(self):
        self.assertEqual(_places(self.rule, b"a\r"), [(1, 3)])

    def test_a_crlf_file_with_one_final_newline_passes(self):
        self.assertEqual(_places(self.rule, b"a\r\nb\r\n"), [])

    def test_a_blank_line_at_the_end_of_a_crlf_file_is_reported(self):
        self.assertEqual(_places(self.rule, b"a\r\n\r\n"), [(2, 1)])

    def test_spaces_before_the_crlf_of_a_blank_last_line_are_not_trailing(
        self,
    ):
        self.assertEqual(_places(self.rule, b"a\n  \r\n"), [(2, 1)])

    def test_blank_lines_of_several_shapes_at_the_end_are_one_finding(self):
        data = b"a\n \n\n\t\n\n"
        self.assertEqual(
            _places(self.rule, data), [(2, 1), (4, 1), (2, 1)]
        )

    def test_a_blank_line_inside_the_file_passes(self):
        self.assertEqual(_places(self.rule, b"a\n\n\nb\n"), [])

    def test_a_blank_line_at_the_start_passes(self):
        self.assertEqual(_places(self.rule, b"\na\n"), [])

    def test_a_missing_newline_is_the_one_finding_for_the_ending(self):
        self.assertEqual(_places(self.rule, b"a\n\n  "), [(3, 1), (3, 3)])

    def test_a_file_of_spaces_with_no_newline_gives_both_faults(self):
        self.assertEqual(_places(self.rule, b"  "), [(1, 1), (1, 3)])

    def test_columns_count_code_points_after_the_mark(self):
        data = BOM + "é\U0001f600 \n".encode()
        self.assertEqual(_places(self.rule, data), [(1, 3)])

    def test_a_second_mark_is_a_character(self):
        self.assertEqual(_places(self.rule, BOM + BOM), [(1, 2)])

    def test_the_detail_does_not_quote_the_line(self):
        outcome = _outcome(self.rule, b"secret \nvalue")
        self.assertEqual(
            [found.detail for found in outcome.findings],
            [
                "the line ends in a space or a tab",
                "the file does not end with a newline",
            ],
        )


class TheFile005Rule(unittest.TestCase):
    def setUp(self):
        self.rule = files.File005()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(files.File005, files.RULES)

    def test_one_blank_line_passes(self):
        self.assertEqual(_places(self.rule, b"a\n\nb\n"), [])

    def test_two_blank_lines_are_reported_at_the_second(self):
        self.assertEqual(_places(self.rule, b"a\n\n\nb\n"), [(3, 1)])

    def test_a_run_of_four_is_one_finding(self):
        self.assertEqual(_places(self.rule, b"a\n\n\n\n\nb\n"), [(3, 1)])

    def test_each_run_is_one_finding(self):
        data = b"a\n\n\nb\n\nc\n\n\nd\n"
        self.assertEqual(_places(self.rule, data), [(3, 1), (8, 1)])

    def test_a_line_of_spaces_and_tabs_is_blank(self):
        self.assertEqual(_places(self.rule, b"a\n \n\t\nb\n"), [(3, 1)])

    def test_a_cr_before_the_lf_does_not_make_a_line_not_blank(self):
        self.assertEqual(_places(self.rule, b"a\r\n\r\n\r\nb\r\n"), [(3, 1)])

    def test_a_non_blank_line_between_blank_lines_ends_the_run(self):
        self.assertEqual(_places(self.rule, b"a\n\n.\n\nb\n"), [])

    def test_a_no_break_space_is_not_blank(self):
        data = "a\n\n\u00a0\nb\n".encode()
        self.assertEqual(_places(self.rule, data), [])

    def test_blank_lines_at_the_start_are_judged(self):
        self.assertEqual(_places(self.rule, b"\n\na\n"), [(2, 1)])

    def test_blank_lines_at_the_end_are_left_to_file_004(self):
        self.assertEqual(_places(self.rule, b"a\n\n\n\n"), [])

    def test_a_file_of_blank_lines_is_left_to_file_004(self):
        self.assertEqual(_places(self.rule, b"\n\n\n"), [])

    def test_a_run_that_reaches_the_end_is_judged_up_to_the_last_text(self):
        self.assertEqual(_places(self.rule, b"a\n\n\nb\n\n\n"), [(3, 1)])

    def test_an_empty_file_passes(self):
        self.assertEqual(_places(self.rule, b""), [])



class TheFile005RuleAroundBlocks(unittest.TestCase):
    def setUp(self):
        self.rule = files.File005()

    def test_blank_lines_in_fenced_code_pass(self):
        data = b"```text\na\n\n\n\nb\n```\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_blank_line_inside_a_fence_and_one_outside_make_no_run(self):
        data = b"```text\na\n\n```\n\nb\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_blank_lines_before_a_fence_are_judged(self):
        data = b"a\n\n\n```text\nb\n```\n"
        self.assertEqual(_places(self.rule, data), [(3, 1)])

    def test_blank_lines_in_an_indented_code_block_are_judged(self):
        data = b"a\n\n    b\n\n\n    c\n"
        self.assertEqual(_places(self.rule, data), [(5, 1)])

    def test_blank_lines_in_front_matter_pass(self):
        data = b"---\na: 1\n\n\nb: 2\n---\n# A\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_a_blank_line_of_front_matter_and_one_after_it_are_no_run(self):
        data = b"---\na: 1\n\n---\n\n# A\n"
        self.assertEqual(_places(self.rule, data), [])

    def test_blank_lines_after_front_matter_are_judged(self):
        data = b"---\na: 1\n---\n\n\n# A\n"
        self.assertEqual(_places(self.rule, data), [(5, 1)])

    def test_an_opening_line_with_no_closing_line_is_not_front_matter(self):
        data = b"---\na: 1\n\n\nb\n"
        self.assertEqual(_places(self.rule, data), [(4, 1)])

    def test_a_file_that_is_not_utf8_is_not_judged(self):
        outcome = _outcome(self.rule, b"a\xe9\n\n\nb\n")
        self.assertEqual(outcome.findings, ())

    def test_the_detail_says_what_was_found(self):
        (found,) = _outcome(self.rule, b"a\n\n\nb\n").findings
        self.assertEqual(
            found.detail, "a blank line follows another blank line"
        )
