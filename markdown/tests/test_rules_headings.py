# python-kind: test
"""Tests of the rules in rules/headings.py.

The golden samples hold a case for each clause. These add the edges:
where a rule has nothing to check, the boundaries between a finding and
none, and text that only looks like a heading.
"""

import codecs
import unittest

from markdowncheck.rules import base, headings
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

NOT_UTF8 = b"# Title\n\n# Title\n\n#### \xff\n"


def _judge(rule: base.Rule, data: bytes) -> base.Outcome:
    return rule.check(Source("a.md", data, parse.parse(data)))


def _positions(rule: base.Rule, text: str) -> list[tuple[int, int]]:
    outcome = _judge(rule, text.encode())
    return [(found.line, found.column) for found in outcome.findings]


class TheHead001Rule(unittest.TestCase):
    def setUp(self):
        self.rule = headings.Head001()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(headings.Head001, headings.RULES)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_judge(self.rule, NOT_UTF8), base.Outcome())

    def test_it_applies_to_an_empty_file(self):
        outcome = _judge(self.rule, b"")
        self.assertTrue(outcome.applicable)
        self.assertEqual(len(outcome.findings), 1)

    def test_it_applies_to_a_file_that_passes(self):
        self.assertEqual(_judge(self.rule, b"# A\n"), base.Outcome(True))

    def test_a_file_of_a_byte_order_mark_alone_has_no_title(self):
        outcome = _judge(self.rule, codecs.BOM_UTF8)
        self.assertEqual(len(outcome.findings), 1)

    def test_a_byte_order_mark_before_the_title_is_not_a_block(self):
        outcome = _judge(self.rule, codecs.BOM_UTF8 + b"# A\n")
        self.assertEqual(outcome, base.Outcome(True))

    def test_a_link_definition_before_the_title_is_the_first_block(self):
        text = "[home]: index.md\n\n# A\n"
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_an_indented_quote_is_reported_at_its_marker(self):
        self.assertEqual(_positions(self.rule, "  > # A\n"), [(1, 3)])

    def test_an_indented_list_is_reported_at_its_marker(self):
        self.assertEqual(_positions(self.rule, "\n  - # A\n"), [(2, 3)])

    def test_a_fence_that_holds_a_title_is_not_a_title(self):
        text = "```text\n# A\n```\n"
        self.assertEqual(_positions(self.rule, text), [(1, 1)])

    def test_an_empty_level_1_heading_is_a_level_1_heading(self):
        self.assertEqual(_positions(self.rule, "#\n"), [])

    def test_seven_hashes_are_a_paragraph(self):
        self.assertEqual(_positions(self.rule, "####### A\n"), [(1, 1)])

    def test_the_detail_does_not_quote_the_file(self):
        outcome = _judge(self.rule, b"zebra\n")
        self.assertNotIn("zebra", outcome.findings[0].detail)


class TheHead002Rule(unittest.TestCase):
    def setUp(self):
        self.rule = headings.Head002()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(headings.Head002, headings.RULES)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_judge(self.rule, NOT_UTF8), base.Outcome())

    def test_it_does_not_apply_to_a_file_with_no_heading(self):
        self.assertEqual(_judge(self.rule, b"Text.\n"), base.Outcome())
        self.assertEqual(_judge(self.rule, b""), base.Outcome())

    def test_it_applies_to_headings_with_no_title_among_them(self):
        self.assertEqual(_judge(self.rule, b"## A\n"), base.Outcome(True))

    def test_the_first_title_passes_wherever_it_is(self):
        text = "Text.\n\n## A\n\n# B\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_first_title_may_be_in_a_quote(self):
        text = "> # A\n\n# B\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_two_empty_level_1_headings_are_two_titles(self):
        self.assertEqual(_positions(self.rule, "#\n\n#\n"), [(3, 1)])

    def test_two_setext_titles_are_two_titles(self):
        text = "A\n=\n\nB\n=\n"
        self.assertEqual(_positions(self.rule, text), [(4, 1)])

    def test_an_indented_setext_title_is_reported_at_its_text(self):
        text = "# A\n\n   B\n===\n"
        self.assertEqual(_positions(self.rule, text), [(3, 4)])

    def test_look_alikes_are_not_titles(self):
        text = "# A\n\n#tag\n\n\\# B\n\n    # C\n\n`# D`\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheHead003Rule(unittest.TestCase):
    def setUp(self):
        self.rule = headings.Head003()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(headings.Head003, headings.RULES)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_judge(self.rule, NOT_UTF8), base.Outcome())

    def test_it_does_not_apply_to_a_file_with_no_heading(self):
        self.assertEqual(_judge(self.rule, b"Text.\n"), base.Outcome())

    def test_it_does_not_apply_to_a_file_with_one_heading(self):
        self.assertEqual(_judge(self.rule, b"###### A\n"), base.Outcome())

    def test_it_applies_from_the_second_heading(self):
        outcome = _judge(self.rule, b"# A\n\n## B\n")
        self.assertEqual(outcome, base.Outcome(True))

    def test_the_same_level_passes(self):
        self.assertEqual(_positions(self.rule, "## A\n\n## B\n"), [])

    def test_going_up_several_levels_passes(self):
        text = "##### A\n\n###### B\n\n# C\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_deepest_skip_is_one_finding(self):
        text = "# A\n\n###### B\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_the_heading_before_is_compared_and_not_the_parent(self):
        text = "# A\n\n### B\n\n#### C\n\n### D\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_a_setext_heading_can_skip_from_nothing_lower(self):
        text = "# A\n\n#### B\n\nC\n---\n\n#### D\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1), (8, 1)])

    def test_a_heading_in_a_list_is_the_heading_before(self):
        text = "# A\n\n- ## B\n\n### C\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_seven_hashes_are_not_a_heading(self):
        text = "# A\n\n## B\n\n####### C\n\n### D\n"
        self.assertEqual(_positions(self.rule, text), [])


class TheHead004Rule(unittest.TestCase):
    def setUp(self):
        self.rule = headings.Head004()

    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(headings.Head004, headings.RULES)

    def test_it_does_not_apply_to_a_file_that_is_not_utf8(self):
        self.assertEqual(_judge(self.rule, NOT_UTF8), base.Outcome())

    def test_it_does_not_apply_to_a_file_with_no_heading(self):
        self.assertEqual(_judge(self.rule, b"Text.\n"), base.Outcome())

    def test_it_applies_to_a_file_with_one_heading(self):
        self.assertEqual(_judge(self.rule, b"## A\n"), base.Outcome(True))

    def test_two_level_1_headings_of_one_text_are_siblings(self):
        self.assertEqual(_positions(self.rule, "# A\n\n# A\n"), [(3, 1)])

    def test_two_empty_heading_texts_are_the_same(self):
        text = "# A\n\n##\n\n## ##\n"
        self.assertEqual(_positions(self.rule, text), [(5, 1)])

    def test_a_tab_after_the_hashes_is_not_part_of_the_text(self):
        text = "## A\n\n##\tA\n"
        self.assertEqual(_positions(self.rule, text), [(3, 1)])

    def test_an_escape_is_compared_as_written(self):
        text = "## A!\n\n## A\\!\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_a_character_reference_is_compared_as_written(self):
        text = "## A & B\n\n## A &amp; B\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_letters_outside_ascii_are_not_normalised(self):
        text = "## Café\n\n## Café\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_the_indent_of_a_later_setext_line_is_not_part_of_the_text(self):
        text = "A\nB\n---\n\nA\n  B\n---\n"
        self.assertEqual(_positions(self.rule, text), [(5, 1)])

    def test_trailing_spaces_of_the_last_setext_line_are_not_text(self):
        text = "A\n---\n\nA   \n---\n"
        self.assertEqual(_positions(self.rule, text), [(4, 1)])


class TheParentsThatHead004Compares(unittest.TestCase):
    def setUp(self):
        self.rule = headings.Head004()

    def test_a_parent_of_the_same_text_is_still_another_parent(self):
        text = "# A\n\n## B\n\n# A\n\n## B\n"
        self.assertEqual(_positions(self.rule, text), [(5, 1)])

    def test_a_level_skipped_down_to_shares_the_parent_above(self):
        text = "# A\n\n### B\n\n## C\n\n### B\n"
        self.assertEqual(_positions(self.rule, text), [])

    def test_no_parent_is_shared_across_a_deeper_heading(self):
        text = "## A\n\n### B\n\n## A\n"
        self.assertEqual(_positions(self.rule, text), [(5, 1)])

    def test_a_heading_in_a_fence_is_no_sibling(self):
        text = "## A\n\n~~~text\n## A\n~~~\n"
        self.assertEqual(_positions(self.rule, text), [])
