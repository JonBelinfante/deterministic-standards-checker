# python-kind: test
"""The last branches of the parser and the schema (PRD AC6).

They are the ones that the other tests do not reach.
"""

from __future__ import annotations

import unittest

from composecheck.schema.registry import default_registry
from composecheck.schema.validator import Validator
from composecheck.yaml.parser import parse
from tests.test_branches_yaml import fails


class TheRemainingBranches(unittest.TestCase):
    def test_a_flow_collection_that_ends_at_the_text_is_never_closed(self):
        fails("a: [", "never closed")

    def test_a_quoted_key_with_no_colon_in_a_block_mapping(self):
        fails('x: 1\n"a" 1\n', "expected ':'")

    def test_a_plain_key_with_a_comment_before_its_colon(self):
        fails("b: 1\na # x: 2\n", "expected ':'")

    def test_a_dash_with_its_item_on_the_next_line(self):
        self.assertEqual(parse(b"-\n  a: 1\n").tree.items[0].keys(), ["a"])

    def test_a_sequence_item_followed_by_a_deeper_dash_is_refused(self):
        fails("- a\n  - b\n", "bad indentation")

    def test_a_block_scalar_with_no_content_in_a_sequence(self):
        self.assertEqual(parse(b"- |\n- x\n").tree.items[0].value, "")

    def test_trailing_spaces_at_the_end_of_the_text(self):
        self.assertEqual(parse(b"a: 1\n   ").tree.keys(), ["a"])

    def test_a_comment_inside_a_flow_plain_value(self):
        self.assertEqual(
            parse(b"a: [x # note\n]\n").tree.get("a").items[0].value, "x"
        )

    def test_an_unevaluated_property_rule_on_a_scalar_is_not_judged(self):
        validator = Validator({}, default_registry())
        self.assertEqual(
            validator.validate(
                parse(b"x\n").tree, {"unevaluatedProperties": False}
            ),
            []
        )
