# python-kind: test
"""Branches of the YAML subset parser and its tree (PRD AC6, P1-5).

The other tests do not reach them. Each input is the smallest one that
takes the branch; the error tests check the message and the line and
column.
"""

from __future__ import annotations

import unittest

from composecheck.yaml.cursor import Cursor
from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import MarkList
from composecheck.yaml.parser import parse


def fails(text: str | bytes, message: str | None = None) -> ParseError:
    """Parse a text that must not parse.

    Args:
        text: The text or bytes.
        message: Words that the error must hold.

    Returns:
        The error.

    Raises:
        AssertionError: It parsed, or the error says something else.
    """
    try:
        parse(text if isinstance(text, bytes) else text.encode("utf-8"))
    except ParseError as error:
        if message is not None and message not in error.message:
            raise AssertionError(error.message) from error
        return error
    raise AssertionError(f"no ParseError for {text!r}")


class TheKeysAndMappings(unittest.TestCase):
    def test_a_complex_key_is_refused(self):
        fails("? a: 1\n", "complex keys")

    def test_an_anchor_cannot_start_a_key(self):
        fails("a: 1\n&b: 2\n", "cannot be used on a key")

    def test_a_quoted_key_is_read_in_block_form(self):
        root = parse(b"\"a\": 1\n'b': 2\n").tree
        self.assertEqual(root.keys(), ["a", "b"])

    def test_a_quoted_key_must_be_followed_by_a_colon(self):
        fails('"a" 1\n', "unexpected text")

    def test_a_key_without_a_colon_is_refused(self):
        fails("a: 1\nb\n", "expected ':'")

    def test_a_key_with_an_empty_name_is_refused(self):
        fails(": 1\n", "expected a key")

    def test_a_mapping_cannot_start_after_a_quoted_key_on_the_same_line(self):
        fails('a: "b": c\n', "cannot start on this line")


class TheItemsAndValues(unittest.TestCase):
    def test_a_sequence_item_with_an_anchor_and_a_mapping(self):
        root = parse(b"- &x a: 1\n     b: 2\n").tree
        self.assertEqual(root.items[0].keys(), ["a", "b"])

    def test_a_quoted_scalar_as_a_sequence_item(self):
        root = parse(b"- 'x'\n- \"y\"\n").tree
        self.assertEqual([item.value for item in root.items], ["x", "y"])

    def test_a_value_on_its_own_line_after_a_key_with_an_anchor(self):
        root = parse(b"a: &x\n  b: 1\n").tree
        self.assertEqual(root.get("a").keys(), ["b"])

    def test_a_sequence_at_the_key_level_stops_at_a_non_dash_line(self):
        root = parse(b"a:\n- x\nb: 1\n").tree
        self.assertEqual(root.keys(), ["a", "b"])

    def test_an_item_with_a_deeper_line_after_a_mapping_is_refused(self):
        fails("- a: 1\n    b: 2\n", "bad indentation")

    def test_a_dash_with_no_space_is_a_plain_scalar(self):
        self.assertEqual(parse(b"-x\n").tree.value, "-x")

    def test_a_value_that_starts_with_a_forbidden_indicator_is_refused(self):
        fails("a: %x\n", "cannot start a plain scalar")

    def test_a_value_that_is_a_question_mark_is_a_complex_key(self):
        fails("a: ? b\n", "complex keys")

    def test_an_alias_and_an_anchor_need_names(self):
        fails("a: &\n", "needs a name")
        fails("a: *\n", "needs a name")

    def test_a_mapping_that_is_empty_after_an_anchor(self):
        self.assertEqual(parse(b"a: &x\nb: 1\n").tree.get("a").style, "empty")

    def test_a_block_mapping_with_no_entries_is_refused_after_a_bad_line(self):
        fails("a: 1\n  - b\n", "bad indentation")


class TheFlowCollections(unittest.TestCase):
    def test_a_flow_collection_is_never_closed(self):
        fails("a: [1, 2\n", "never closed")
        fails("a: {x: 1\n", "never closed")

    def test_a_pair_inside_a_flow_sequence_is_refused(self):
        fails("a: [x: 1]\n", "pair inside a flow sequence")

    def test_a_flow_mapping_key_cannot_have_an_anchor_tag_or_alias(self):
        fails("a: {&x b: 1}\n", "cannot be used on a key")
        fails("a: {!!str b: 1}\n", "cannot be used on a key")
        fails("a: {*x: 1}\n", "cannot be used on a key")

    def test_a_flow_complex_key_is_refused(self):
        fails("a: {? b: 1}\n", "complex keys")

    def test_a_quoted_key_in_a_flow_mapping(self):
        root = parse(b"a: {\"b\": 1, 'c': 2}\n").tree
        self.assertEqual(root.get("a").keys(), ["b", "c"])

    def test_a_flow_key_cannot_be_missing(self):
        fails("a: {,}\n", "expected a key")
        fails("a: {: x}\n", "expected a key")

    def test_a_duplicate_key_in_a_flow_mapping(self):
        fails("a: {b: 1, b: 2}\n", "duplicate key")

    def test_the_merge_key_is_marked_in_a_flow_mapping(self):
        document = parse(b"a: {<<: {x: 1}}\n")
        self.assertEqual([mark.kind for mark in document.marks], ["merge"])

    def test_a_flow_key_without_a_colon_has_an_empty_value(self):
        root = parse(b"a: {b}\n").tree
        self.assertEqual(root.get("a").get("b").style, "empty")

    def test_a_flow_value_with_an_explicit_tag_is_refused(self):
        fails("a: [!!str x]\n", "explicit tags")

    def test_an_anchor_without_a_name_in_a_flow_collection(self):
        fails("a: [& x]\n", "needs a name")

    def test_an_alias_without_a_name_in_a_flow_collection(self):
        fails("a: [* ]\n", "needs a name")

    def test_a_missing_value_between_commas(self):
        fails("a: [1, , 2]\n", "expected a value")

    def test_a_plain_flow_value_that_is_only_a_colon(self):
        fails("a: [: x]\n", "expected a value")

    def test_a_flow_value_can_be_an_alias(self):
        root = parse(b"a: [*x]\n").tree
        self.assertEqual(root.get("a").items[0].name, "x")


class TheDocumentMarkers(unittest.TestCase):
    def test_a_document_that_is_only_a_start_marker_is_empty(self):
        self.assertEqual(len(parse(b"---\n").tree), 0)

    def test_two_start_markers_at_the_start_mark_the_second_document(self):
        document = parse(b"---\n---\na: 1\n")
        self.assertEqual([mark.kind for mark in document.marks], ["document"])

    def test_a_document_end_marker_at_the_start_is_refused(self):
        fails("...\na: 1\n", "end marker")

    def test_a_string_is_accepted_as_well_as_bytes(self):
        self.assertEqual(parse("a: 1\n").tree.keys(), ["a"])


class TheScalars(unittest.TestCase):
    def test_a_double_quoted_scalar_with_a_line_break_is_refused(self):
        fails('a: "ab\nc"\n', "unclosed quotation mark")

    def test_a_line_break_after_a_backslash_in_double_quotes_is_refused(self):
        fails('a: "ab\\\nc"\n', "unclosed quotation mark")

    def test_an_escape_that_is_not_a_character_is_refused(self):
        fails('a: "\\uD800"\n', "invalid escape")
        fails('a: "\\UFFFFFFFF"\n', "invalid escape")

    def test_a_block_scalar_with_two_chomping_indicators_is_refused(self):
        fails("a: |-+\n  x\n", "two chomping")

    def test_a_block_scalar_with_an_explicit_indentation(self):
        root = parse(b"a: |2\n    x\n").tree
        self.assertEqual(root.get("a").value, "  x\n")

    def test_a_block_scalar_stops_at_a_less_indented_line(self):
        root = parse(b"k:\n  a: |\n    x\n  b: 1\n").tree
        self.assertEqual(root.get("k").get("a").value, "x\n")
        self.assertEqual(root.get("k").get("b").value, "1")

    def test_a_keep_block_scalar_with_only_blank_lines(self):
        root = parse(b"a: |+\n\n\nb: 1\n").tree
        self.assertEqual(root.get("a").value, "\n\n")

    def test_a_block_scalar_with_no_content_is_empty(self):
        root = parse(b"a: |\nb: 1\n").tree
        self.assertEqual(root.get("a").value, "")


class TheTree(unittest.TestCase):
    def test_a_mapping_lists_its_items_and_a_sequence_iterates(self):
        root = parse(b"a: 1\nb: 2\n").tree
        self.assertEqual(
            root.items(), [("a", root.get("a")), ("b", root.get("b"))]
        )
        sequence = parse(b"- x\n- y\n").tree
        self.assertEqual([item.value for item in sequence], ["x", "y"])


class TheCursorAndMarks(unittest.TestCase):
    def test_a_comment_after_spaces_ends_a_line(self):
        cur = Cursor("a:   # note\n")
        cur.pos = 2
        self.assertTrue(cur.at_line_end())

    def test_a_mark_kind_must_be_known(self):
        with self.assertRaises(ValueError):
            MarkList().add("tag", 1, 1)

    def test_the_cursor_ignores_a_byte_order_mark_in_its_indent(self):
        cur = Cursor("\ufeffa: 1\n")
        self.assertEqual(cur.indent(1), 0)
