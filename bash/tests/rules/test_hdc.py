# python-kind: test
"""Tests for HDC-001 to HDC-005 (bashcheck/rules/hdc.py)."""
import unittest

from bashcheck.config import ConstructLimits, Thresholds
from bashcheck.rules import nam
from bashcheck.rules.hdc import (
    UPPER_SNAKE,
    Hdc001,
    Hdc002,
    Hdc003,
    Hdc004,
    Hdc005,
)
from tests.helpers import run_rule
from tests.lower_snake_support import short_upper_names


def seen(rule, text, config=None):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.
        config: The thresholds, or None for the defaults.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = run_rule(rule, text, config)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Hdc001Rule(unittest.TestCase):
    def test_double_quoted_delimiter_counts_as_quoted(self):
        self.assertEqual(seen(Hdc001, 'cat <<"USAGE"\nx\nUSAGE\n'), (True, []))

    def test_quoted_body_with_dollar_text_is_fine(self):
        self.assertEqual(
            seen(Hdc001, "cat <<'USAGE'\ncost: $5\nUSAGE\n"), (True, [])
        )

    def test_command_substitution_and_arithmetic_are_expansions(self):
        self.assertEqual(
            seen(Hdc001, "cat <<A\n$(date)\nA\ncat <<B\n$((1+1))\nB\n"),
            (True, []),
        )

    def test_no_here_document(self):
        self.assertEqual(seen(Hdc001, "echo a\n"), (False, []))


class Hdc002Rule(unittest.TestCase):
    def test_indented_body_text_is_data(self):
        self.assertEqual(
            seen(Hdc002, "cat <<'USAGE'\n    indented\nUSAGE\n"), (True, [])
        )


class Hdc003Rule(unittest.TestCase):
    def test_both_patterns_accept_exactly_upper_snake_case(self):
        for name, expected in short_upper_names():
            self.assertEqual(
                [
                    bool(each.match(name))
                    for each in (UPPER_SNAKE, nam.UPPER_SNAKE)
                ],
                [expected, expected],
                name,
            )

    def test_digits_and_underscores(self):
        self.assertEqual(
            seen(Hdc003, "cat <<'HELP_TEXT_2'\nx\nHELP_TEXT_2\n"), (True, [])
        )

    def test_double_underscore_is_not_snake_case(self):
        self.assertEqual(
            seen(Hdc003, "cat <<'A__B'\nx\nA__B\n"), (True, [(1, 5)])
        )

    def test_generic_names(self):
        self.assertEqual(
            seen(Hdc003, "cat <<'END'\nx\nEND\ncat <<'EOT'\ny\nEOT\n"),
            (True, [(1, 5), (4, 5)]),
        )


class Hdc004Rule(unittest.TestCase):
    BODY = "cat <<'USAGE'\n" + "x\n" * 3 + "USAGE\n"

    def test_threshold(self):
        self.assertEqual(
            seen(
                Hdc004,
                self.BODY,
                Thresholds(constructs=ConstructLimits(max_heredoc_lines=2)),
            ),
            (True, [(1, 5)]),
        )
        self.assertEqual(
            seen(
                Hdc004,
                self.BODY,
                Thresholds(constructs=ConstructLimits(max_heredoc_lines=3)),
            ),
            (True, []),
        )

    def test_blank_lines_count(self):
        self.assertEqual(
            seen(
                Hdc004,
                "cat <<'U'\n\n\n\nU\n",
                Thresholds(constructs=ConstructLimits(max_heredoc_lines=2)),
            ),
            (True, [(1, 5)]),
        )


class Hdc005Rule(unittest.TestCase):
    def test_eval_and_sudo_sh(self):
        self.assertEqual(
            seen(Hdc005, "eval <<'X'\na\nX\nsudo sh <<'Y'\nb\nY\n"),
            (True, [(1, 6), (4, 9)]),
        )

    def test_piped_into_a_shell_later_in_the_pipeline(self):
        self.assertEqual(
            seen(Hdc005, "cat <<'X' | tee log | bash\na\nX\n"),
            (True, [(1, 5)]),
        )

    def test_piped_to_something_else(self):
        self.assertEqual(seen(Hdc005, "cat <<'X' | sort\na\nX\n"), (True, []))
