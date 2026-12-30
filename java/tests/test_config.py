# python-kind: test
"""The three thresholds (C-2, Java decision 010)."""

import unittest

from javacheck import config
from javacheck.config import ConfigError, Thresholds, parse


class TheDefaults(unittest.TestCase):
    def test_the_defaults(self):
        self.assertEqual(parse(""), Thresholds())
        self.assertEqual(Thresholds().max_file_lines, 500)
        self.assertEqual(Thresholds().max_class_methods, 15)
        self.assertEqual(Thresholds().max_class_fields, 10)

    def test_the_order_is_the_header_order(self):
        order = ("max_class_fields", "max_class_methods", "max_file_lines")
        self.assertEqual(tuple(Thresholds().as_dict()), order)
        self.assertEqual(config.NAMES, order)

    def test_comments_and_blank_lines_keep_the_defaults(self):
        self.assertEqual(parse("# a\n\n   \n\t# b\n"), Thresholds())


class TheValues(unittest.TestCase):
    def test_one_value_changes_one_default(self):
        self.assertEqual(
            parse("max_file_lines = 300\n"), Thresholds(max_file_lines=300)
        )

    def test_all_three(self):
        got = parse(
            "max_class_fields=2\nmax_class_methods =3\n" "  max_file_lines= 4"
        )
        self.assertEqual(got, Thresholds(2, 3, 4))

    def test_every_line_end(self):
        got = parse(
            "max_class_fields = 2\rmax_class_methods = 3\r\n"
            "max_file_lines = 4\n"
        )
        self.assertEqual(got, Thresholds(2, 3, 4))

    def test_one_is_allowed(self):
        self.assertEqual(parse("max_file_lines = 1").max_file_lines, 1)


class TheRefusals(unittest.TestCase):
    def _refused(self, text, line):
        with self.assertRaises(ConfigError) as raised:
            parse(text)
        self.assertIn(f"config line {line}:", str(raised.exception))
        return str(raised.exception)

    def test_a_rule_identifier(self):
        self._refused("JAV-STRUCT-010 = 3", 1)
        self._refused("STRUCT-010 = 3", 1)

    def test_another_name(self):
        self._refused("\nmax_line_length = 100", 2)
        self._refused("MAX_FILE_LINES = 5", 1)

    def test_a_repeated_name(self):
        self._refused("max_file_lines = 5\nmax_file_lines = 6", 2)

    def test_a_malformed_line(self):
        self._refused("max_file_lines 5", 1)
        self._refused("# ok\nnonsense", 2)
        self._refused("= 5", 1)

    def test_a_missing_value(self):
        self._refused("max_file_lines =", 1)

    def test_a_value_below_one(self):
        self._refused("max_class_fields = 0", 1)
        self._refused("max_class_fields = 000", 1)

    def test_a_value_that_is_not_a_whole_number(self):
        for value in ["-3", "+3", "2.5", "1e3", "abc", "5 6", "\u0663"]:
            with self.subTest(value=value):
                self._refused(f"max_file_lines = {value}", 1)

    def test_a_value_too_long_to_read(self):
        self._refused("max_file_lines = " + "9" * 5000, 1)

    def test_text_that_is_not_valid(self):
        self._refused("max_file_lines = 5\ud800", 1)

    def test_the_value_is_not_printed_back(self):
        message = self._refused("max_file_lines = secret", 1)
        self.assertNotIn("secret", message)
