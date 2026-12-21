# python-kind: test
"""Tests of the table finder, on the examples of the GFM specification.

The examples are those of section 4.10, Tables (extension), of the
GitHub Flavored Markdown specification 0.29 (Markdown decision 018).
"""

import unittest

from markdowncheck.syntax import tables, tree


def _lines(text: str) -> tuple[tree.Line, ...]:
    return tuple(
        tree.Line(number, 1, line)
        for number, line in enumerate(text.split("\n"), start=1)
    )


class TheSpecExamples(unittest.TestCase):
    def test_a_header_a_delimiter_and_a_row_make_a_table(self):
        text = "| foo | bar |\n| --- | --- |\n| baz | bim |"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_pipes_at_the_start_and_end_are_optional(self):
        text = "| abc | defghi |\n:-: | -----------:\nbar | baz"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_an_escaped_pipe_is_not_a_cell_break(self):
        text = "| f\\|oo  |\n| ------ |\n| b `\\|` az |\n| b **\\|** im |"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_a_row_of_text_under_the_table_is_part_of_it(self):
        text = "| abc | def |\n| --- | --- |\n| bar | baz |\nbar"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_a_header_and_a_delimiter_of_unequal_cells_are_no_table(self):
        text = "| abc | def |\n| --- |\n| bar |"
        self.assertIsNone(tables.find(_lines(text)))

    def test_rows_may_have_fewer_or_more_cells(self):
        text = "| abc | def |\n| --- | --- |\n| bar |\n| bar | baz | boo |"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_a_table_with_no_rows_is_a_table(self):
        text = "| abc | def |\n| --- | --- |"
        self.assertEqual(tables.find(_lines(text)), 0)


class TheEdges(unittest.TestCase):
    def test_text_above_the_header_is_not_part_of_the_table(self):
        text = "Some text\n| a | b |\n| - | - |"
        self.assertEqual(tables.find(_lines(text)), 1)

    def test_a_paragraph_with_one_line_has_no_table(self):
        self.assertIsNone(tables.find(_lines("| a | b |")))

    def test_a_delimiter_needs_a_hyphen_in_every_cell(self):
        delimiters = ("| : | : |", "| -- | |", "| -a- | - |", "| :: | - |")
        for delimiter in delimiters:
            with self.subTest(delimiter=delimiter):
                text = f"| a | b |\n{delimiter}"
                self.assertIsNone(tables.find(_lines(text)))

    def test_alignment_colons_belong_to_a_delimiter_cell(self):
        text = "| a | b | c |\n| :- | :-: | -: |"
        self.assertEqual(tables.find(_lines(text)), 0)

    def test_lines_with_no_pipe_make_no_table(self):
        self.assertIsNone(tables.find(_lines("a\n:-:")))

    def test_a_one_column_table_needs_a_pipe(self):
        self.assertEqual(tables.find(_lines("| a |\n| - |")), 0)

    def test_a_lone_pipe_has_no_cells(self):
        self.assertIsNone(tables.find(_lines("|\n|")))

    def test_an_escaped_closing_pipe_makes_a_cell(self):
        self.assertEqual(tables.find(_lines("| a \\|\n| - |")), 0)
        self.assertIsNone(tables.find(_lines("| a | b \\|\n| - | - | - |")))

    def test_an_escaped_backslash_leaves_the_pipe_a_break(self):
        self.assertEqual(tables.find(_lines("| a \\\\|\n| - |")), 0)

    def test_the_first_table_in_a_paragraph_is_found(self):
        text = "| a |\n| - |\n| b |\n| - |"
        self.assertEqual(tables.find(_lines(text)), 0)
