# python-kind: test
"""The YAML subset parser (P1-1 to P1-6; design 4.8; PRD section 14).

Each construct is tested on a small input, and each error at the line
and column it is reported at (P1-5).
"""

from __future__ import annotations

import unittest

from composecheck.yaml.errors import ParseError
from composecheck.yaml.parser import parse
from composecheck.yaml.tree import Alias, Mapping, Sequence


def _tree_of(text):
    return parse(text.encode("utf-8") if isinstance(text, str) else text).tree


def _marks_of(text):
    marks = parse(text.encode("utf-8")).marks
    return [(mark.kind, mark.line, mark.column) for mark in marks]


def _error_of(text):
    with _RaisedParseError() as caught:
        parse(text.encode("utf-8") if isinstance(text, str) else text)
    return caught.exception


class _RaisedParseError:
    # A context that records the ParseError raised inside it; the
    # helpers above are not methods, so they cannot use assertRaises.
    def __enter__(self):
        self.exception = None
        return self

    def __exit__(self, kind, value, traceback):
        if kind is None:
            raise AssertionError("expected a ParseError, none was raised")
        if issubclass(kind, ParseError):
            self.exception = value
            return True
        return False



class TheTree(unittest.TestCase):
    def test_a_mapping_keeps_its_keys_in_order_and_looks_them_up(self):
        root = _tree_of("b: 1\na: 2\n")
        self.assertIsInstance(root, Mapping)
        self.assertEqual(root.keys(), ["b", "a"])
        self.assertEqual(root.get("a").value, "2")
        self.assertIn("b", root)
        self.assertNotIn("c", root)
        self.assertIsNone(root.get("c"))
        self.assertEqual(len(root), 2)

    def test_every_node_has_the_line_and_byte_column_where_it_starts(self):
        root = _tree_of("a:\n  bb: x\n")
        self.assertEqual((root.line, root.column), (1, 1))
        inner = root.get("a")
        self.assertEqual((inner.line, inner.column), (2, 3))
        key, value = inner.entries[0]
        self.assertEqual((key.line, key.column), (2, 3))
        self.assertEqual((value.line, value.column), (2, 7))

    def test_an_empty_file_is_an_empty_mapping(self):
        self.assertIsInstance(_tree_of(""), Mapping)
        self.assertEqual(len(_tree_of("# only a comment\n\n")), 0)

    def test_a_byte_order_mark_is_skipped_and_columns_count_its_bytes(self):
        root = _tree_of("\ufeffa: 1\n".encode("utf-8"))
        self.assertEqual(root.keys(), ["a"])
        key, _ = root.entries[0]
        self.assertEqual((key.line, key.column), (1, 4))


class TheBlockStructure(unittest.TestCase):
    def test_nested_mappings_and_sequences(self):
        root = _tree_of("a:\n  b: 1\n  c:\n    - x\n    - y: 2\n      z: 3\n")
        self.assertEqual(root.get("a").get("b").value, "1")
        sequence = root.get("a").get("c")
        self.assertIsInstance(sequence, Sequence)
        self.assertEqual(sequence.items[0].value, "x")
        self.assertEqual(sequence.items[1].keys(), ["y", "z"])

    def test_a_key_with_nothing_after_it_has_an_empty_value(self):
        root = _tree_of("a:\nb: 1\n")
        self.assertEqual(root.get("a").style, "empty")
        self.assertEqual(root.get("a").value, "")

    def test_a_sequence_may_sit_at_the_same_indentation_as_its_key(self):
        root = _tree_of("services:\n- a\n- b\nnetworks: x\n")
        self.assertEqual(
            [item.value for item in root.get("services").items], ["a", "b"]
        )
        self.assertEqual(root.get("networks").value, "x")

    def test_nested_sequences_and_a_dash_then_a_mapping(self):
        root = _tree_of("- - a\n  - b\n- k: 1\n")
        self.assertEqual(
            [item.value for item in root.items[0].items], ["a", "b"]
        )
        self.assertEqual(root.items[1].keys(), ["k"])

    def test_a_value_on_the_next_line_is_read(self):
        root = _tree_of("a:\n  just a value\n")
        self.assertEqual(root.get("a").value, "just a value")

    def test_a_scalar_document(self):
        self.assertEqual(_tree_of("just text\n").value, "just text")


class TheScalars(unittest.TestCase):
    def test_a_comment_after_a_value_is_not_part_of_it(self):
        root = _tree_of(
            "a: x # note\nb: y#z\nc: 'q # not comment'\n# full line\n"
        )
        self.assertEqual(root.get("a").value, "x")
        self.assertEqual(root.get("b").value, "y#z")
        self.assertEqual(root.get("c").value, "q # not comment")

    def test_colons_inside_a_value_are_kept(self):
        root = _tree_of("image: nginx:1.27\nurl: http://example.com:80/x\n")
        self.assertEqual(root.get("image").value, "nginx:1.27")
        self.assertEqual(root.get("url").value, "http://example.com:80/x")

    def test_single_quotes_double_a_quote_to_escape_it(self):
        self.assertEqual(_tree_of("a: 'it''s'\n").get("a").value, "it's")

    def test_double_quotes_take_escapes(self):
        root = _tree_of('a: "tab\\there \\u00e9 \\x41 \\"q\\""\n')
        self.assertEqual(root.get("a").value, 'tab\there é A "q"')
        self.assertEqual(root.get("a").style, "double")

    def test_a_literal_block_keeps_its_line_breaks(self):
        self.assertEqual(
            _tree_of("a: |\n  one\n  two\n").get("a").value, "one\ntwo\n"
        )

    def test_a_literal_block_with_strip_and_keep_chomping(self):
        self.assertEqual(_tree_of("a: |-\n  one\n").get("a").value, "one")
        self.assertEqual(
            _tree_of("a: |+\n  one\n\nb: 1\n").get("a").value, "one\n\n"
        )

    def test_a_folded_block_joins_lines_and_keeps_blank_lines(self):
        self.assertEqual(
            _tree_of("a: >\n  one\n  two\n\n  three\n").get("a").value,
            "one two\nthree\n"
        )

    def test_a_block_scalar_inside_a_sequence(self):
        root = _tree_of("- |\n  x\n  y\n- z\n")
        self.assertEqual(root.items[0].value, "x\ny\n")
        self.assertEqual(root.items[1].value, "z")

    def test_a_block_scalar_stops_at_the_next_key(self):
        root = _tree_of("a: |\n  inside\nb: after\n")
        self.assertEqual(root.get("a").value, "inside\n")
        self.assertEqual(root.get("b").value, "after")


class TheFlowCollections(unittest.TestCase):
    def test_nested_flow_collections_inside_a_block(self):
        root = _tree_of('a: [1, "two", {k: v, z: [ ]}]\n')
        items = root.get("a").items
        self.assertEqual(items[0].value, "1")
        self.assertEqual(items[1].value, "two")
        self.assertEqual(items[2].keys(), ["k", "z"])
        self.assertEqual(len(items[2].get("z")), 0)

    def test_a_flow_sequence_may_run_over_lines_and_end_with_a_comma(self):
        root = _tree_of("a: [\n  x,  # first\n  y,\n]\nb: 1\n")
        self.assertEqual(
            [item.value for item in root.get("a").items], ["x", "y"]
        )
        self.assertEqual(root.get("b").value, "1")

    def test_a_plain_scalar_in_flow_may_run_over_a_line_break(self):
        self.assertEqual(
            _tree_of("a: [one\n  two]\n").get("a").items[0].value, "one two"
        )

    def test_empty_flow_collections_and_an_empty_flow_value(self):
        root = _tree_of("a: {}\nb: []\nc: {k: }\n")
        self.assertEqual(len(root.get("a")), 0)
        self.assertEqual(len(root.get("b")), 0)
        self.assertEqual(root.get("c").get("k").style, "empty")

    def test_a_flow_collection_may_be_followed_by_a_comment(self):
        self.assertEqual(
            _tree_of("a: [1] # note\n").get("a").items[0].value, "1"
        )


class TheMarks(unittest.TestCase):
    def test_anchor_alias_and_merge_key_marks_have_positions(self):
        text = "base: &b\n  x: 1\nd:\n  <<: *b\n  y: 2\n"
        self.assertEqual(
            _marks_of(text),
            [("anchor", 1, 7), ("merge", 4, 3), ("alias", 4, 7)]
        )

    def test_an_alias_is_kept_in_the_tree_and_never_resolved(self):
        root = _tree_of("base: &b\n  x: 1\nd: *b\n")
        self.assertIsInstance(root.get("d"), Alias)
        self.assertEqual(root.get("d").name, "b")

    def test_an_ampersand_or_star_in_text_is_not_a_mark(self):
        self.assertEqual(
            _marks_of("a: \"&x *y\"  # &z *w\nb: x&y\nc: '*q'\n"), []
        )

    def test_a_flow_anchor_is_marked(self):
        self.assertEqual(
            _marks_of("a: [&x 1, *x]\n"), [("anchor", 1, 5), ("alias", 1, 11)]
        )

    def test_a_leading_document_marker_is_not_marked(self):
        self.assertEqual(_marks_of("---\na: 1\n"), [])
        self.assertEqual(_tree_of("---\na: 1\n").keys(), ["a"])

    def test_a_second_document_is_marked_and_only_the_first_is_read(self):
        document = parse("a: 1\n---\nb: 2\n".encode("utf-8"))
        self.assertEqual(document.tree.keys(), ["a"])
        self.assertEqual(
            [(mark.kind, mark.line, mark.column) for mark in document.marks],
            [("document", 2, 1)]
        )

    def test_the_marks_of_a_file_are_in_the_order_they_appear(self):
        kinds = [kind for kind, _, _ in _marks_of("a: &x 1\nb: *x\nc: &y 2\n")]
        self.assertEqual(kinds, ["anchor", "alias", "anchor"])


class _ErrorTests(unittest.TestCase):
    def _assert_error(self, text, line, column):
        caught = _error_of(text)
        self.assertEqual(
            (caught.line, caught.column), (line, column), caught.message
        )
        return caught


class TheErrors(_ErrorTests):
    """Errors inside one value or line."""

    def test_a_tab_in_the_indentation_is_reported(self):
        self._assert_error("a:\n\tb: 1\n", 2, 1)

    def test_an_indentation_that_matches_no_level_is_reported(self):
        self._assert_error("a:\n    b: 1\n  c: 2\n", 3, 3)

    def test_a_deeper_line_after_a_plain_value_is_reported(self):
        self._assert_error("a: one\n  two\n", 2, 3)

    def test_a_multi_line_plain_value_in_a_block_is_reported(self):
        self._assert_error("a:\n  one\n  two\n", 3, 3)

    def test_an_unclosed_double_quote_is_reported_at_the_quote(self):
        self._assert_error('a: "abc\n', 1, 4)

    def test_an_unclosed_single_quote_is_reported_at_the_quote(self):
        self._assert_error("a: 'abc\n", 1, 4)

    def test_an_explicit_tag_is_reported(self):
        self._assert_error("a: !!str 1\n", 1, 4)

    def test_a_duplicate_key_is_reported_at_the_second_key(self):
        self._assert_error("a: 1\nb: 2\na: 3\n", 3, 1)

    def test_text_after_a_quoted_value_is_reported(self):
        self._assert_error('a: "x" y\n', 1, 8)

    def test_an_unclosed_flow_is_reported_at_its_bracket(self):
        self._assert_error("a: [1, 2\n", 1, 4)

    def test_a_flow_collection_missing_a_comma_is_reported(self):
        # at the brace, where a comma or ] was due
        self._assert_error("a: [1 2 {x] \n", 1, 9)


class TheMoreErrors(_ErrorTests):
    """Errors of structure, escapes and documents."""

    def test_a_mapping_cannot_start_after_a_key_on_the_same_line(self):
        self._assert_error("a: b: c\n", 1, 5)  # at the second colon

    def test_a_sequence_cannot_start_after_a_key_on_the_same_line(self):
        self._assert_error("a: - b\n", 1, 4)

    def test_an_unknown_escape_is_reported_at_the_backslash(self):
        self._assert_error('a: "\\q"\n', 1, 5)

    def test_an_invalid_hex_escape_is_reported_at_the_backslash(self):
        self._assert_error('a: "\\xZZ"\n', 1, 5)

    def test_a_complex_key_is_reported(self):
        self._assert_error("? a\n: b\n", 1, 1)

    def test_a_document_end_marker_is_reported(self):
        self._assert_error("a: 1\n...\n", 2, 1)

    def test_stray_text_after_the_document_is_reported(self):
        self._assert_error("a: 1\n- b\n", 2, 1)

    def test_bytes_that_are_not_utf8_are_reported_at_the_bad_byte(self):
        with self.assertRaises(ParseError) as caught:
            parse(b"a: \xff\n")
        self.assertEqual(
            (caught.exception.line, caught.exception.column), (1, 4)
        )

    def test_a_bad_indentation_indicator_is_reported(self):
        self._assert_error("a: |0\n  x\n", 1, 5)  # at the digit

    def test_the_error_message_names_the_line_and_column(self):
        self.assertEqual(
            str(_error_of("a:\n\tb: 1\n")),
            "line 2, column 1: a tab cannot be used for indentation"
        )


class TheNestingLimit(unittest.TestCase):
    def _nested(self, levels):
        lines = [
            "  " * level + "k:" + (" v" if level == levels - 1 else "")
            for level in range(levels)
        ]
        return "\n".join(lines) + "\n"

    def test_a_file_at_the_limit_parses(self):
        root = _tree_of(self._nested(64))
        self.assertIsInstance(root, Mapping)

    def test_a_file_one_level_over_the_limit_is_refused_at_that_level(self):
        caught = _error_of(self._nested(65))
        self.assertEqual(caught.line, 65)
        self.assertIn("64 levels", caught.message)

    def test_flow_nesting_counts_the_same_way(self):
        # The root mapping is level 1, so 63 flow levels reach 64 and 64
        # flow levels are one over the limit.
        ok = "a: " + "[" * 63 + "]" * 63 + "\n"
        self.assertIsInstance(_tree_of(ok), Mapping)
        over = "a: " + "[" * 64 + "]" * 64 + "\n"
        self.assertEqual(_error_of(over).line, 1)


class TheParseIsDeterministic(unittest.TestCase):
    def test_the_same_bytes_give_the_same_tree_and_marks(self):
        data = b"a: &x [1, {b: *x}]\nc: |\n  text\n"
        first = parse(data)
        second = parse(data)
        self.assertEqual(first.tree.keys(), second.tree.keys())
        self.assertEqual(first.marks, second.marks)
