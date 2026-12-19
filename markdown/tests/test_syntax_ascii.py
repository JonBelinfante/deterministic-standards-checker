# python-kind: test
"""The ASCII sets and the fold of A to Z (Markdown decision 001)."""

import unittest

from markdowncheck.syntax import ascii as sets


def _range(first: int, last: int) -> set[str]:
    return {chr(point) for point in range(first, last + 1)}


class CharacterSets(unittest.TestCase):
    def test_uppercase(self):
        self.assertEqual(sets.UPPERCASE, _range(0x41, 0x5A))

    def test_lowercase(self):
        self.assertEqual(sets.LOWERCASE, _range(0x61, 0x7A))

    def test_letters(self):
        self.assertEqual(sets.LETTERS, _range(0x41, 0x5A) | _range(0x61, 0x7A))

    def test_digits(self):
        self.assertEqual(sets.DIGITS, set("0123456789"))

    def test_alphanumeric(self):
        expected = _range(0x30, 0x39) | _range(0x41, 0x5A) | _range(0x61, 0x7A)
        self.assertEqual(sets.ALPHANUMERIC, expected)

    def test_hex_digits(self):
        self.assertEqual(sets.HEX_DIGITS, set("0123456789abcdefABCDEF"))

    def test_punctuation_is_the_four_ranges_of_the_specification(self):
        expected = (
            _range(0x21, 0x2F)
            | _range(0x3A, 0x40)
            | _range(0x5B, 0x60)
            | _range(0x7B, 0x7E)
        )
        self.assertEqual(sets.PUNCTUATION, expected)
        self.assertEqual(len(sets.PUNCTUATION), 32)

    def test_control(self):
        self.assertEqual(sets.CONTROL, _range(0x00, 0x1F) | {"\x7f"})

    def test_space_or_tab(self):
        self.assertEqual(sets.SPACE_OR_TAB, {" ", "\t"})

    def test_every_ascii_character_has_its_place(self):
        printed = sets.ALPHANUMERIC | sets.PUNCTUATION | {" "}
        self.assertEqual(printed | sets.CONTROL, _range(0x00, 0x7F))
        self.assertFalse(printed & sets.CONTROL)

    def test_no_character_outside_ascii_is_in_any_set(self):
        outside = [
            "\x80", "\x85", "\xa0", "\xe9", "١", " ", " ",
            "K", "！", "Ａ", "１", "﻿",
        ]
        every = (
            sets.LETTERS | sets.DIGITS | sets.HEX_DIGITS | sets.PUNCTUATION
            | sets.CONTROL | sets.SPACE_OR_TAB
        )
        for character in outside:
            with self.subTest(character=character):
                self.assertNotIn(character, every)


class Fold(unittest.TestCase):
    def test_each_capital_folds_to_its_small_letter(self):
        for offset in range(26):
            with self.subTest(offset=offset):
                self.assertEqual(
                    sets.fold(chr(0x41 + offset)), chr(0x61 + offset)
                )

    def test_every_other_ascii_character_stays(self):
        for character in sorted(_range(0x00, 0x7F) - _range(0x41, 0x5A)):
            with self.subTest(character=character):
                self.assertEqual(sets.fold(character), character)

    def test_letters_outside_ascii_stay(self):
        letters = [
            "\xc9", "Σ", "K", "İ", "ẞ", "Ａ", "\xdf",
        ]
        for character in letters:
            with self.subTest(character=character):
                self.assertEqual(sets.fold(character), character)

    def test_a_whole_text(self):
        self.assertEqual(sets.fold("HtTp://\xc9XAMPLE K9"),
                         "http://\xc9xample K9")

    def test_an_empty_text(self):
        self.assertEqual(sets.fold(""), "")
