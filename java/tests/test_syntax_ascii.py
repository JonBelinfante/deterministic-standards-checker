# python-kind: test
"""The ASCII character sets and the fold of A to Z."""

import string
import unittest

from javacheck.syntax import ascii as ascii_sets


class TheSets(unittest.TestCase):
    def test_each_set_holds_exactly_its_characters(self):
        self.assertEqual(ascii_sets.UPPER, set(string.ascii_uppercase))
        self.assertEqual(ascii_sets.LOWER, set(string.ascii_lowercase))
        self.assertEqual(ascii_sets.LETTERS, set(string.ascii_letters))
        self.assertEqual(ascii_sets.DIGITS, set(string.digits))
        self.assertEqual(ascii_sets.HEX_DIGITS, set(string.hexdigits))

    def test_every_code_point_is_classified_without_unicode_data(self):
        for code in range(0x3000):
            char = chr(code)
            with self.subTest(code=code):
                ascii_letter = char in string.ascii_letters
                self.assertEqual(ascii_sets.is_letter(char), ascii_letter)
                self.assertEqual(
                    ascii_sets.is_upper(char), char in string.ascii_uppercase
                )
                self.assertEqual(
                    ascii_sets.is_lower(char), char in string.ascii_lowercase
                )
                self.assertEqual(
                    ascii_sets.is_digit(char), char in string.digits
                )
                self.assertEqual(
                    ascii_sets.is_hex_digit(char), char in string.hexdigits
                )

    def test_look_alikes_are_not_ascii(self):
        for char in ("\u0660", "\uff21", "\u212a", "\u0131", "\u00e9"):
            with self.subTest(char=char):
                self.assertFalse(ascii_sets.is_letter(char))
                self.assertFalse(ascii_sets.is_digit(char))
                self.assertFalse(ascii_sets.is_hex_digit(char))


class TheFold(unittest.TestCase):
    def test_capitals_become_small_letters(self):
        self.assertEqual(
            ascii_sets.fold(string.ascii_uppercase), string.ascii_lowercase
        )

    def test_everything_else_is_unchanged(self):
        text = string.ascii_lowercase + string.digits + " _$-\t\n\u0130\u212a"
        self.assertEqual(ascii_sets.fold(text), text)

    def test_the_empty_text(self):
        self.assertEqual(ascii_sets.fold(""), "")

    def test_a_marker_is_folded_in_a_mixed_case(self):
        self.assertEqual(ascii_sets.fold("NoSonar \u00c9"), "nosonar \u00c9")


if __name__ == "__main__":
    unittest.main()
