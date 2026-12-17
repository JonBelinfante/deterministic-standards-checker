# python-kind: test
"""A place in a line, with tab stops of four (standard decision C2)."""

import unittest

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor


class Cursors(unittest.TestCase):
    def test_indent_counts_tabs_to_the_next_stop(self):
        rows = [
            (Cursor(1, "one"), (0, 0)),
            (Cursor(1, "   one"), (3, 3)),
            (Cursor(1, "\tone"), (4, 1)),
            (Cursor(1, "  \t one"), (5, 4)),
            (Cursor(1, ">\tone", 1, 1), (3, 2)),
            (Cursor(1, "\tone", 0, 2), (2, 1)),
        ]
        for cursor, expected in rows:
            with self.subTest(cursor=cursor):
                self.assertEqual(cursor.indent(), expected)

    def test_past_stops_at_the_limit_at_text_and_at_the_end(self):
        rows = [
            ("      one", 4, (4, 4)),
            ("  one", 4, (2, 2)),
            ("  ", 4, (2, 2)),
            ("\tone", 4, (1, 4)),
            ("\tone", 2, (0, 2)),
            (" \tone", 3, (1, 3)),
            ("one", 0, (0, 0)),
        ]
        for text, columns, (offset, column) in rows:
            with self.subTest(text=text, columns=columns):
                read = Cursor(1, text).past(columns)
                self.assertEqual(read, Cursor(1, text, offset, column))

    def test_past_goes_on_from_inside_a_tab(self):
        part = Cursor(1, "\tone").past(2)
        self.assertEqual(part.past(2), Cursor(1, "\tone", 1, 4))

    def test_blank(self):
        self.assertTrue(Cursor(1, "").blank)
        self.assertTrue(Cursor(1, "> \t", 1, 1).blank)
        self.assertFalse(Cursor(1, "\r").blank)

    def test_a_block_starts_after_three_columns_and_not_after_four(self):
        self.assertEqual(Cursor(1, "one").block_start(), 0)
        self.assertEqual(Cursor(1, "   one").block_start(), 3)
        self.assertIsNone(Cursor(1, "    one").block_start())
        self.assertIsNone(Cursor(1, "\tone").block_start())
        self.assertEqual(Cursor(1, "\t one", 0, 2).block_start(), 2)

    def test_the_remainder_is_at_its_column_of_the_file(self):
        rest = Cursor(3, "\tone", 1, 4).remainder()
        self.assertEqual(rest, tree.Line(3, 2, "one"))
