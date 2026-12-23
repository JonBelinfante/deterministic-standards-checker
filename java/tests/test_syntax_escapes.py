# python-kind: test
"""The translation of Unicode escapes, JLS 3.3."""

import random
import unittest

from javacheck.syntax.escapes import translate


class Plain(unittest.TestCase):
    def test_no_escape_is_unchanged(self):
        result = translate("a\\nb")
        self.assertEqual(result.text, "a\\nb")
        self.assertEqual(result.offsets, (0, 1, 2, 3, 4))
        self.assertIsNone(result.error)

    def test_empty(self):
        result = translate("")
        self.assertEqual((result.text, result.offsets), ("", (0,)))

    def test_cr_is_kept(self):
        self.assertEqual(translate("a\r\nb").text, "a\r\nb")


class Escapes(unittest.TestCase):
    def test_one_escape_and_its_offsets(self):
        result = translate("x\\u0041y")
        self.assertEqual(result.text, "xAy")
        self.assertEqual(result.offsets, (0, 1, 7, 8))

    def test_many_u(self):
        result = translate("\\uuuu0041!")
        self.assertEqual(result.text, "A!")
        self.assertEqual(result.offsets, (0, 9, 10))

    def test_hex_digits_of_either_case(self):
        self.assertEqual(translate("\\u00e9\\u00E9").text, "\u00e9\u00e9")

    def test_two_in_a_row(self):
        result = translate("\\u0041\\u0042")
        self.assertEqual(result.text, "AB")
        self.assertEqual(result.offsets, (0, 6, 12))

    def test_a_surrogate_pair_is_two_units(self):
        result = translate("\\ud83d\\ude00")
        self.assertEqual(len(result.text), 2)
        self.assertEqual(result.offsets, (0, 6, 12))

    def test_a_line_end_by_escape_is_translated(self):
        self.assertEqual(translate("a\\u000ab").text, "a\nb")

    def test_a_non_hex_after_four_digits_is_text(self):
        self.assertEqual(translate("\\u00410").text, "A0")


class Backslashes(unittest.TestCase):
    def test_an_even_run_before_u_is_an_escape(self):
        result = translate("\\\\\\u0041")
        self.assertEqual(result.text, "\\\\A")
        self.assertEqual(result.offsets, (0, 1, 2, 8))

    def test_an_odd_run_is_not_an_escape(self):
        result = translate("\\\\u0041")
        self.assertEqual(result.text, "\\\\u0041")
        self.assertIsNone(result.error)

    def test_an_odd_run_with_a_malformed_tail_is_not_an_error(self):
        self.assertIsNone(translate("\\\\uZZ").error)

    def test_a_run_of_four_is_even(self):
        self.assertEqual(translate("\\\\\\\\\\u0041").text, "\\\\\\\\A")

    def test_a_run_of_three_is_odd(self):
        self.assertEqual(translate("\\\\\\u0041").text, "\\\\A")
        self.assertEqual(translate("a\\\\\\\\u0041").text, "a\\\\\\\\u0041")

    def test_a_translated_backslash_starts_nothing(self):
        result = translate("\\u005cu0041")
        self.assertEqual(result.text, "\\u0041")
        self.assertEqual(result.offsets, (0, 6, 7, 8, 9, 10, 11))

    def test_a_translated_backslash_does_not_count_in_a_run(self):
        result = translate("\\u005c\\u0041")
        self.assertEqual(result.text, "\\A")
        self.assertEqual(result.offsets, (0, 6, 12))

    def test_a_backslash_that_is_not_before_u(self):
        self.assertEqual(translate("\\n\\u0041").text, "\\nA")


class Malformed(unittest.TestCase):
    def test_too_few_digits(self):
        result = translate("ab\\u00")
        self.assertEqual(result.error, 2)
        self.assertEqual(result.text, "ab")
        self.assertEqual(result.offsets, (0, 1, 2))

    def test_a_bad_digit(self):
        self.assertEqual(translate("\\u00G1").error, 0)

    def test_no_digits(self):
        self.assertEqual(translate("x\\u").error, 1)
        self.assertEqual(translate("x\\uuu").error, 1)

    def test_first_error_stops(self):
        result = translate("\\u0041\\uzz\\u0042")
        self.assertEqual(result.text, "A")
        self.assertEqual(result.error, 6)


class Random(unittest.TestCase):
    def test_seeded_input_never_raises_and_offsets_rise(self):
        rng = random.Random(20261223)
        pieces = ["\\", "u", "0", "4", "1", "a", "G", "\n", "\r", "é", " "]
        for _ in range(3000):
            raw = "".join(rng.choice(pieces) for _ in range(rng.randrange(14)))
            result = translate(raw)
            self.assertEqual(len(result.offsets), len(result.text) + 1)
            self.assertEqual(list(result.offsets), sorted(set(result.offsets)))
            self.assertLessEqual(result.offsets[-1], len(raw))
            if result.error is None:
                self.assertEqual(result.offsets[-1], len(raw))
            else:
                self.assertEqual(result.offsets[-1], result.error)


if __name__ == "__main__":
    unittest.main()
