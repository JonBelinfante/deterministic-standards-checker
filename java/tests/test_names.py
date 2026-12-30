# python-kind: test
"""The case style of a name, its first word and single letters."""

import string
import unittest

from javacheck import names

# name, upper camel, lower camel, upper snake, test method
STYLES = [
    ("Foo", 1, 0, 0, 0),
    ("FooBar", 1, 0, 0, 0),
    ("Foo2", 1, 0, 0, 0),
    ("A", 1, 0, 1, 0),
    ("Foo_Bar", 0, 0, 0, 0),
    ("Foo$", 0, 0, 0, 0),
    ("fooBar", 0, 1, 0, 1),
    ("foo", 0, 1, 0, 1),
    ("a", 0, 1, 0, 1),
    ("foo2", 0, 1, 0, 1),
    ("foo2Bar", 0, 1, 0, 1),
    ("x1", 0, 1, 0, 1),
    ("fooBAR", 0, 1, 0, 1),
    ("$foo", 0, 0, 0, 0),
    ("foo$bar", 0, 0, 0, 0),
    ("foo$", 0, 0, 0, 0),
    ("2foo", 0, 0, 0, 0),
    ("", 0, 0, 0, 0),
    ("_", 0, 0, 0, 0),
    ("__", 0, 0, 0, 0),
    ("_foo", 0, 0, 0, 0),
    ("foo_", 0, 0, 0, 0),
    ("foo_bar", 0, 0, 0, 1),
    ("fooBar_bazQux", 0, 0, 0, 1),
    ("foo__bar", 0, 0, 0, 1),
    ("foo_Bar", 0, 0, 0, 0),
    ("foo_2bar", 0, 0, 0, 0),
    ("foo_bar_baz", 0, 0, 0, 1),
    ("FOO", 1, 0, 1, 0),
    ("MAX_VALUE", 0, 0, 1, 0),
    ("MAX_2", 0, 0, 1, 0),
    ("A1_B2", 0, 0, 1, 0),
    ("MAX__VALUE", 0, 0, 0, 0),
    ("_MAX", 0, 0, 0, 0),
    ("MAX_", 0, 0, 0, 0),
    ("1MAX", 0, 0, 0, 0),
    ("MAX$VALUE", 0, 0, 0, 0),
    ("Max_Value", 0, 0, 0, 0),
    ("café", 0, 0, 0, 0),
    ("Café", 0, 0, 0, 0),
    ("fooé", 0, 0, 0, 0),
    ("éfoo", 0, 0, 0, 0),
    ("Éfoo", 0, 0, 0, 0),
    ("ÉCOLE", 0, 0, 0, 0),
    ("MAX_É", 0, 0, 0, 0),
    ("foo\u0080", 0, 0, 0, 0),
    ("foo\u00e9_bar", 0, 0, 0, 0),
    ("Foo\U0001d400", 0, 0, 0, 0),
    ("ｆoo", 0, 0, 0, 0),
]

FIRST_WORDS = [
    ("getName", "get"),
    ("get", "get"),
    ("get2", "get"),
    ("get2Name", "get"),
    ("isEmpty", "is"),
    ("x", "x"),
    ("X", ""),
    ("Get", ""),
    ("2get", ""),
    ("", ""),
    ("get$Name", "get$"),
    ("to_string", "to"),
    ("caféBar", "café"),
    ("naïve1", "naïve"),
    ("\u0080aB", "\u0080a"),
    ("calculate_total", "calculate"),
    ("_calculate", ""),
    ("get_", "get"),
    ("a1b", "a"),
    ("hashCode", "hash"),
    ("toString", "to"),
    ("onResponse", "on"),
]

SINGLES = [
    ("a", True),
    ("z", True),
    ("A", True),
    ("Z", True),
    ("i", True),
    ("T", True),
    ("_", False),
    ("$", False),
    ("1", False),
    ("é", False),
    ("\u0080", False),
    ("Ω", False),
    ("ab", False),
    ("a1", False),
    ("", False),
]


class TheCaseStyles(unittest.TestCase):
    def test_the_table_holds_at_least_forty_names(self):
        self.assertGreaterEqual(len(STYLES), 40)
        self.assertTrue(any("$" in row[0] for row in STYLES))
        self.assertTrue(
            any(
                any(char in string.digits for char in row[0]) for row in STYLES
            )
        )
        written = "".join(row[0] for row in STYLES)
        self.assertTrue(any(ord(char) >= 0x80 for char in written))

    def test_each_name_has_the_styles_in_its_row(self):
        checks = (
            names.is_upper_camel,
            names.is_lower_camel,
            names.is_upper_snake,
            names.is_test_method_name,
        )
        for name, *expected in STYLES:
            for check, want in zip(checks, expected, strict=False):
                with self.subTest(name=name, check=check.__name__):
                    self.assertIs(check(name), bool(want))


class TheFirstWord(unittest.TestCase):
    def test_each_name_has_its_first_word(self):
        for name, word in FIRST_WORDS:
            with self.subTest(name=name):
                self.assertEqual(names.first_word(name), word)


class TheSingleLetters(unittest.TestCase):
    def test_each_name_is_or_is_not_a_single_letter(self):
        for name, expected in SINGLES:
            with self.subTest(name=name):
                self.assertIs(names.is_single_letter(name), expected)
