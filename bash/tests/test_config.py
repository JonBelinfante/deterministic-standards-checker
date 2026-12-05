# python-kind: test
"""Tests for bashcheck/config.py (PRD F10, AC8).

Tests for bashcheck/config.py: thresholds and nothing else (PRD F10,
AC8).
"""
import unittest

from bashcheck import config


class Defaults(unittest.TestCase):
    def test_the_standards_limits(self):
        thresholds = config.Thresholds()
        self.assertEqual(
            (
                thresholds.layout.max_line_length,
                thresholds.layout.max_function_lines,
                thresholds.layout.max_nesting_depth,
            ),
            (100, 40, 3),
        )
        self.assertEqual(
            (
                thresholds.layout.max_list_chain,
                thresholds.layout.max_pipeline_stages,
                thresholds.layout.max_file_lines,
            ),
            (3, 4, 400),
        )
        self.assertEqual(
            (
                thresholds.constructs.max_elif_branches,
                thresholds.constructs.max_heredoc_lines,
                thresholds.constructs.max_function_params,
            ),
            (2, 20, 4),
        )
        self.assertEqual(
            (
                thresholds.tiers.max_small_lines,
                thresholds.tiers.max_medium_lines,
            ),
            (20, 99),
        )

    def test_order_is_the_order_in_the_verdict_header(self):
        self.assertEqual(
            list(config.Thresholds().as_dict()),
            [
                "max_line_length",
                "max_function_lines",
                "max_nesting_depth",
                "max_list_chain",
                "max_pipeline_stages",
                "max_file_lines",
                "max_elif_branches",
                "max_heredoc_lines",
                "max_function_params",
                "max_small_lines",
                "max_medium_lines",
            ],
        )


class Parsing(unittest.TestCase):
    def test_a_value_overrides_the_default(self):
        self.assertEqual(
            config.parse("max_line_length = 80\n").layout.max_line_length, 80
        )
        self.assertEqual(
            config.parse("max_line_length=80").layout.max_line_length, 80
        )

    def test_comments_and_blank_lines_are_allowed(self):
        thresholds = config.parse("# a comment\n\n  max_file_lines = 500  \n")
        self.assertEqual(thresholds.layout.max_file_lines, 500)

    def test_an_empty_file_gives_the_defaults(self):
        self.assertEqual(config.parse(""), config.Thresholds())

    def test_zero_is_a_valid_value(self):
        self.assertEqual(
            config.parse("max_elif_branches = 0").constructs.max_elif_branches,
            0,
        )

    def test_only_thresholds_can_be_set(self):
        for line in (
            "rule = off",
            "disable = BSH-QUO-001",
            "BSH-QUO-001 = 0",
            "severity = low",
        ):
            with (
                self.subTest(line=line),
                self.assertRaisesRegex(config.ConfigError, "not a threshold"),
            ):
                config.parse(line)

    def test_errors_name_the_line(self):
        with self.assertRaisesRegex(config.ConfigError, "config line 2"):
            config.parse("max_line_length = 80\nbogus = 1\n")

    def test_a_name_set_twice(self):
        with self.assertRaisesRegex(config.ConfigError, "set twice"):
            config.parse("max_line_length = 80\nmax_line_length = 90\n")

    def test_values_must_be_plain_whole_numbers(self):
        for bad in ("-1", "+1", "1.5", "1e3", "ten", "1 2", "0x10", "٣"):
            with (
                self.subTest(value=bad),
                self.assertRaisesRegex(config.ConfigError, "whole number"),
            ):
                config.parse(f"max_line_length = {bad}")

    def test_a_missing_value_and_a_missing_equals(self):
        with self.assertRaisesRegex(config.ConfigError, "missing"):
            config.parse("max_line_length =")
        with self.assertRaisesRegex(config.ConfigError, "name = integer"):
            config.parse("max_line_length 80")

    def test_the_result_cannot_be_changed(self):
        with self.assertRaises(Exception):
            config.Thresholds().layout.max_line_length = 1
