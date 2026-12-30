# python-kind: test
"""The value of a whole number, the end of a string and a URL line."""

import unittest

from javacheck import literals

BACKSLASH = chr(92)
NEWLINE = BACKSLASH + "n"
LONG_OK = "1" * 64
LONG_BAD = "1" * 65

VALUES = [
    ("0", 0),
    ("1", 1),
    ("2", 2),
    ("42", 42),
    ("2147483648", 2147483648),
    ("1_000", 1000),
    ("1_0_0", 100),
    ("1_000_000L", 1000000),
    ("5L", 5),
    ("5l", 5),
    ("0L", 0),
    ("0x1F", 31),
    ("0X1f", 31),
    ("0xfffffee", 268435438),
    ("0xFF_FFL", 65535),
    ("0b101", 5),
    ("0B11", 3),
    ("0b1_0", 2),
    ("0b1L", 1),
    ("017", 15),
    ("00", 0),
    ("0_7", 7),
    ("07L", 7),
    ("010", 8),
    (LONG_OK, int(LONG_OK)),
    (LONG_BAD, None),
    ("0x" + "f" * 62, int("f" * 62, 16)),
    ("0x" + "f" * 63, None),
    ("1.5", None),
    ("1e3", None),
    ("1.", None),
    ("1f", None),
    ("1d", None),
    ("1F", None),
    ("0x1p3", None),
    ("0x1.8p1", None),
    (".5", None),
    ("08", None),
    ("0b2", None),
    ("0x", None),
    ("0xL", None),
    ("L", None),
    ("", None),
    ("0b", None),
]

STRINGS = [
    ('"a' + NEWLINE + '"', True),
    ('"' + NEWLINE + '"', True),
    ('"a' + NEWLINE + 'b"', False),
    ('"a' + NEWLINE + NEWLINE + '"', True),
    ('"a' + BACKSLASH * 2 + 'n"', False),
    ('"a' + BACKSLASH * 3 + 'n"', True),
    ('"a' + BACKSLASH * 4 + 'n"', False),
    ('"a\\u005cn"', True),
    ('"a\\u005c\\u005cn"', False),
    ('"a"', False),
    ('""', False),
    ('"n"', False),
    ('"a' + NEWLINE, False),
    ("'" + NEWLINE + "'", False),
    ('"""\n a' + NEWLINE + '"""', False),
    ('"""a"""', False),
    ('"\\012"', False),
    ('"\\r\\n"', True),
]

LINES = [
    ("https://example.org/a/b", True),
    ("   https://example.org/a/b", True),
    ("\t http://x.y/z?q=1#f  ", True),
    ("ftp://h", True),
    ("git+ssh://host/repo.git", True),
    ("a1-b.c://x", True),
    ("https://", False),
    ("://x", False),
    ("1http://x", False),
    ("ht tp://x", False),
    ("https://a b", False),
    ("see https://example.org", False),
    ("https://example.org end", False),
    ("// https://example.org", True),
    ("* https://example.org", True),
    ("/** https://example.org", True),
    ("//https://example.org", True),
    ("*https://example.org  ", True),
    ("    /**   https://example.org\t", True),
    ("  * http://a.b/c", True),
    ("// https://example.org end", False),
    ("* see https://example.org", False),
    ("/** https://example.org */", False),
    ("// https://a.org https://b.org", False),
    ("https://a.org https://b.org", False),
    ("//", False),
    ("*", False),
    ("/**", False),
    ("// *", False),
    ("/// https://example.org", False),
    ("# https://example.org", False),
    ("// // https://example.org", False),
    ("mailto:a@b", False),
    ("", False),
    ("   ", False),
    ("a_b://x", False),
]


class WholeValue(unittest.TestCase):
    def test_the_value_of_each_spelling(self):
        for text, expected in VALUES:
            with self.subTest(text=text):
                self.assertEqual(literals.whole_value(text), expected)

    def test_the_limit_is_64_characters(self):
        self.assertEqual(len(LONG_OK), literals.MAX_LITERAL)
        self.assertIsNone(literals.whole_value(LONG_BAD))


class EndsWithNewline(unittest.TestCase):
    def test_each_string(self):
        for text, expected in STRINGS:
            with self.subTest(text=text):
                self.assertIs(literals.ends_with_newline(text), expected)


class OnlyUrl(unittest.TestCase):
    def test_each_line(self):
        for line, expected in LINES:
            with self.subTest(line=line):
                self.assertIs(literals.is_only_url(line), expected)


class TheIntegralValue(unittest.TestCase):
    def test_a_whole_decimal_floating_point_literal_has_its_value(self):
        rows = [
            ("2.0", 2),
            ("0.0", 0),
            ("1e0", 1),
            ("20d", 20),
            ("2f", 2),
            ("0.2e1", 2),
            ("200e-2", 2),
            ("1_0.0", 10),
            ("2.", 2),
            ("0e5", 0),
            ("1E1F", 10),
        ]
        for text, expected in rows:
            with self.subTest(text):
                self.assertEqual(literals.integral_value(text), expected)

    def test_a_fraction_a_huge_number_or_a_hexadecimal_literal_has_none(self):
        for text in (
            "1.5",
            ".5",
            "0.25",
            "1e30",
            "0x1p3",
            "",
            "1" * 65,
            "1e-1",
        ):
            with self.subTest(text):
                self.assertIsNone(literals.integral_value(text))
