# python-kind: test
"""The last line of a file, as the imports look for blank lines."""

import unittest

from javacheck import imports
from javacheck.syntax.decode import decode


class TheLastLine(unittest.TestCase):
    def test_a_last_line_with_nothing_on_it_is_blank(self):
        decoded = decode(b"a\n\n")
        self.assertEqual(len(decoded.lines.starts), 3)
        self.assertTrue(imports._line_is_blank(decoded, 3))

    def test_a_last_line_of_blanks_without_an_end_is_blank(self):
        decoded = decode(b"a\n \t")
        self.assertTrue(imports._line_is_blank(decoded, 2))

    def test_a_last_line_with_text_and_no_end_is_not_blank(self):
        decoded = decode(b"a\n  b")
        self.assertFalse(imports._line_is_blank(decoded, 2))

    def test_a_line_before_the_last_is_judged_without_its_end(self):
        decoded = decode(b"\n x\n")
        self.assertTrue(imports._line_is_blank(decoded, 1))
        self.assertFalse(imports._line_is_blank(decoded, 2))
