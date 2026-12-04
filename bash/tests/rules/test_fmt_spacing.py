# python-kind: test
"""Tests for FMT-006 to FMT-008 (bashcheck/rules/fmt_spacing.py)."""

import unittest

from tests.rules.fmt_support import F1, F2, found, where


class Wrapped(unittest.TestCase):
    """FMT-006: one argument on each continuation line."""

    def test_two_arguments_on_a_line(self):
        self.assertEqual(
            where("mycmd --one \\\n  --two --three\n", "FMT-006"), [(2, 1)]
        )

    def test_option_and_value_may_share_a_line(self):
        self.assertEqual(
            where(
                'mycmd \\\n  --first "${1}" \\\n  --second "${2}"\n', "FMT-006"
            ),
            [],
        )

    def test_two_options_are_not_an_option_and_value(self):
        self.assertEqual(where("cmd -a \\\n  -b\n", "FMT-006"), [])
        self.assertEqual(where("cmd \\\n  -a -b\n", "FMT-006"), [(2, 1)])

    def test_three_words_and_a_quoted_value(self):
        self.assertEqual(where("mycmd a \\\n  b c d\n", "FMT-006"), [(2, 1)])
        self.assertEqual(where("cmd \\\n  -x 'a b' \\\n  -y\n", "FMT-006"), [])

    def test_prefix_assignments_are_on_the_first_line(self):
        self.assertEqual(where("A=1 B=2 \\\n  mycmd x\n", "FMT-006"), [(2, 1)])

    def test_a_command_on_one_line_is_not_wrapped(self):
        self.assertEqual(where("cmd a b c d e f g\n", "FMT-006"), [])


class Arrays(unittest.TestCase):
    """FMT-007: name=(a b c)."""

    def test_correct_forms(self):
        for text in (
            "a=(1 2 3)\n",
            "a=()\n",
            "a+=(x y)\n",
            "d=(\n  one\n  two\n)\n",
        ):
            self.assertEqual(where(text, "FMT-007"), [], text)

    def test_a_tab_between_elements(self):
        self.assertEqual(where("a=(1\t2)\n", "FMT-007"), [(1, 5)])

    def test_space_after_open_before_close_and_doubled(self):
        self.assertEqual(where("a=( 1 2 3)\n", "FMT-007"), [(1, 4)])
        self.assertEqual(where("a=(1 2 3 )\n", "FMT-007"), [(1, 9)])
        self.assertEqual(where("a=(1  2 3)\n", "FMT-007"), [(1, 6)])

    def test_empty_array_with_spaces(self):
        self.assertEqual(where("a=(  )\n", "FMT-007"), [(1, 4)])
        self.assertEqual(where("a=( )\n", "FMT-007"), [(1, 4)])

    def test_one_finding_per_line_the_first_fault(self):
        self.assertEqual(where("a=(  1  2  )\n", "FMT-007"), [(1, 4)])

    def test_elements_with_quotes_and_substitutions(self):
        self.assertEqual(
            where('declare -a b=( "x y" $(cmd) )\n', "FMT-007"), [(1, 15)]
        )
        self.assertEqual(where('declare -a b=("x y" $(cmd))\n', "FMT-007"), [])

    def test_multi_line_array_indentation_is_fmt_001_and_fmt_002(self):
        text = "e=(\n    wide\n   narrow\n )\n"
        self.assertEqual(found(text), [(F1, 2), (F1, 3), (F2, 4)])
        self.assertEqual(where(text, "FMT-007"), [])


class Spacing(unittest.TestCase):
    """FMT-008: `; then` and `; do`, and case pattern lists."""

    def test_space_before_semicolon(self):
        self.assertEqual(
            where("if true ; then\n  :\nfi\n", "FMT-008"), [(1, 8)]
        )

    def test_no_space_after_semicolon(self):
        self.assertEqual(where("if true;then\n  :\nfi\n", "FMT-008"), [(1, 9)])

    def test_both_faults_report_the_first(self):
        self.assertEqual(
            where("for i in 1 2 ;do\n  :\ndone\n", "FMT-008"), [(1, 13)]
        )

    def test_semicolon_between_commands_is_lay_004s(self):
        self.assertEqual(where("echo a ;\necho a ; echo b\n", "FMT-008"), [])

    def test_semicolon_in_a_string_or_arithmetic_for(self):
        self.assertEqual(
            where(
                "echo ';' \"a ; b\"\nfor ((i = 0; i < 3; i++)); do :; done\n",
                "FMT-008",
            ),
            [],
        )

    def test_case_pattern_space_before_paren(self):
        self.assertEqual(
            where("case x in\n  a )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )
        self.assertEqual(
            where("case x in\n  * )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )

    def test_case_pattern_list_spacing(self):
        self.assertEqual(
            where("case x in\n  b|c)\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )
        self.assertEqual(
            where("case x in\n  d |e )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 6)],
        )
        self.assertEqual(
            where("case x in\n  f | g)\n    :\n    ;;\nesac\n", "FMT-008"), []
        )
