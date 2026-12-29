# python-kind: test
"""Bytes to text, the table of lines and the faults of the bytes."""

import random
import unittest

from javacheck.syntax import errors
from javacheck.syntax.decode import decode


class TheText(unittest.TestCase):
    def test_plain_text(self):
        result = decode(b"class A {}\n")
        self.assertEqual(result.text, "class A {}\n")
        self.assertTrue(result.valid)
        self.assertFalse(result.bom)
        self.assertIsNone(result.fault)

    def test_the_empty_file(self):
        result = decode(b"")
        self.assertEqual(result.text, "")
        self.assertTrue(result.valid)
        self.assertEqual(result.lines.starts, (0,))
        self.assertEqual(result.lines.ends, ("",))

    def test_a_byte_order_mark_is_removed_and_flagged(self):
        result = decode(b"\xef\xbb\xbfab\n")
        self.assertTrue(result.bom)
        self.assertEqual(result.text, "ab\n")
        self.assertEqual(result.lines.position(0), (1, 1))

    def test_a_mark_in_the_middle_stays_text(self):
        result = decode(b"a\xef\xbb\xbf")
        self.assertFalse(result.bom)
        self.assertEqual(result.text, "a\ufeff")

    def test_non_ascii_text_is_kept(self):
        self.assertEqual(
            decode("\u00e9\U0001f600".encode()).text, "\u00e9\U0001f600"
        )


class TheLines(unittest.TestCase):
    def test_each_line_end(self):
        result = decode(b"a\nb\rc\r\nd")
        self.assertEqual(result.lines.starts, (0, 2, 4, 7))
        self.assertEqual(result.lines.ends, ("\n", "\r", "\r\n", ""))

    def test_a_final_line_end_leaves_an_empty_last_line(self):
        result = decode(b"a\n")
        self.assertEqual(result.lines.starts, (0, 2))
        self.assertEqual(result.lines.ends, ("\n", ""))

    def test_two_cr_are_two_ends_and_lf_cr_are_two(self):
        self.assertEqual(decode(b"\r\r").lines.ends, ("\r", "\r", ""))
        self.assertEqual(decode(b"\n\r").lines.ends, ("\n", "\r", ""))

    def test_other_separators_do_not_end_a_line(self):
        text = "a\x0bb\x0cc\x1cd\x85e\u2028f\u2029g"
        result = decode(text.encode())
        self.assertEqual(result.lines.starts, (0,))

    def test_the_first_cr(self):
        self.assertIsNone(decode(b"a\nb\n").cr)
        self.assertEqual(decode(b"a\nbc\r\nd\r").cr, (2, 3))
        self.assertEqual(decode(b"\r").cr, (1, 1))

    def test_a_cr_in_invalid_bytes_is_found(self):
        result = decode(b"a\r\n\xff")
        self.assertEqual(result.cr, (1, 2))
        self.assertEqual(result.lines.ends, ("\r\n", ""))

    def test_positions_across_lines(self):
        lines = decode(b"ab\r\ncd\ref").lines
        self.assertEqual(lines.position(0), (1, 1))
        self.assertEqual(lines.position(1), (1, 2))
        self.assertEqual(lines.position(2), (1, 3))
        self.assertEqual(lines.position(4), (2, 1))
        self.assertEqual(lines.position(7), (3, 1))
        self.assertEqual(lines.position(8), (3, 2))


class TheColumns(unittest.TestCase):
    def test_columns_count_code_points(self):
        text = "\u00e9\u4e2d\U0001f600x\n"
        result = decode(text.encode())
        self.assertEqual(result.lines.position(text.index("x")), (1, 4))

    def test_a_tab_is_one_column(self):
        result = decode(b"\t\tx")
        self.assertEqual(result.lines.position(2), (1, 3))

    def test_a_combining_mark_is_a_column(self):
        text = "e\u0301x"
        result = decode(text.encode())
        self.assertEqual(result.lines.position(2), (1, 3))


class TheControls(unittest.TestCase):
    def test_no_control_in_ordinary_text(self):
        result = decode(b"a\tb\r\nc\n \x7e")
        self.assertIsNone(result.null)
        self.assertIsNone(result.control)

    def test_a_null_is_a_control(self):
        result = decode(b"ab\n\x00")
        self.assertEqual(result.null, (2, 1))
        self.assertEqual(result.control, (2, 1))

    def test_a_control_that_is_not_null(self):
        result = decode(b"ab\x01\x00")
        self.assertEqual(result.control, (1, 3))
        self.assertEqual(result.null, (1, 4))

    def test_each_control_character_is_found_and_tab_lf_cr_are_not(self):
        for code in range(0xA0):
            result = decode(chr(code).encode())
            expected = (1, 1) if code < 0x20 or 0x7F <= code else None
            if code in (9, 10, 13):
                expected = None
            with self.subTest(code=code):
                self.assertEqual(result.control, expected)

    def test_bidirectional_and_ordinary_non_ascii_are_not_controls(self):
        result = decode("\u202e\u00a0\u00e9".encode())
        self.assertIsNone(result.control)

    def test_null_in_invalid_bytes(self):
        result = decode(b"\x00\xff")
        self.assertEqual(result.null, (1, 1))
        self.assertFalse(result.valid)


class TheBytesThatAreNotUtf8(unittest.TestCase):
    def test_a_lone_continuation_byte(self):
        result = decode(b"ab\n\xe9x")
        self.assertFalse(result.valid)
        self.assertEqual(result.text, "")
        self.assertEqual(result.fault, (2, 1))

    def test_the_fault_column_counts_code_points_before_it(self):
        result = decode("\u00e9\u4e2d".encode() + b"\xff")
        self.assertEqual(result.fault, (1, 3))

    def test_a_truncated_sequence_and_an_overlong_form(self):
        for data in (b"\xe4\xb8", b"\xc0\xaf", b"\xed\xa0\x80", b"\xf8"):
            with self.subTest(data=data):
                result = decode(data)
                self.assertFalse(result.valid)
                self.assertEqual(result.fault, (1, 1))

    def test_a_mark_then_invalid_bytes(self):
        result = decode(b"\xef\xbb\xbf\xff")
        self.assertTrue(result.bom)
        self.assertFalse(result.valid)
        self.assertEqual(result.fault, (1, 1))

    def test_the_kind_of_the_failure_is_named(self):
        self.assertEqual(errors.ParseError("encoding").kind, "encoding")

    def test_random_bytes_never_raise(self):
        rng = random.Random(20261222)
        for _ in range(2000):
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(40)))
            result = decode(data)
            with self.subTest(data=data):
                self.assertEqual(result.valid, result.fault is None)
                if not result.valid:
                    self.assertEqual(result.text, "")
                self.assertEqual(
                    len(result.lines.starts), len(result.lines.ends)
                )

    def test_random_valid_text_round_trips(self):
        rng = random.Random(7)
        pool = "ab \t\r\n\x00\x01\u00e9\u4e2d\U0001f600"
        for _ in range(500):
            text = "".join(rng.choice(pool) for _ in range(rng.randrange(30)))
            result = decode(text.encode())
            with self.subTest(text=text):
                expected = text[1:] if text.startswith("\ufeff") else text
                self.assertEqual(result.text, expected)
                self.assertEqual(result.lines.starts[0], 0)
                self.assertEqual(result.cr is None, "\r" not in text)
