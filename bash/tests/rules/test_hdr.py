# python-kind: test
"""Tests for HDR-001 to HDR-005 (bashcheck/rules/hdr.py)."""
import unittest

from bashcheck.rules.hdr import Hdr001, Hdr002, Hdr003, Hdr004, Hdr005
from tests.helpers import run_rule


def seen(rule, text):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = run_rule(rule, text)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Hdr001Rule(unittest.TestCase):
    def test_trailing_space_is_not_exact(self):
        self.assertEqual(
            seen(Hdr001, "#!/usr/bin/env bash \necho a\n"), (True, [(1, 1)])
        )

    def test_empty_file(self):
        self.assertEqual(seen(Hdr001, ""), (False, []))


class Hdr002Rule(unittest.TestCase):
    def test_declaration_after_the_first_statement_does_not_count(self):
        self.assertEqual(
            seen(Hdr002, "echo a\n# script-kind: executable\n"),
            (True, [(1, 1)]),
        )

    def test_value_with_trailing_text(self):
        self.assertEqual(
            seen(Hdr002, "# script-kind: executable script\necho a\n"),
            (True, [(1, 1)]),
        )


class Hdr003Rule(unittest.TestCase):
    def test_purpose_inside_the_header_block_only(self):
        self.assertEqual(
            seen(Hdr003, "#!/usr/bin/env bash\n\n# Purpose: x\necho a\n"),
            (True, []),
        )


class Hdr004Rule(unittest.TestCase):
    def test_requires_between_usage_and_exit_codes(self):
        text = (
            "# script-kind: executable\n# Purpose: p\n# Usage: u\n# "
            "Requires: none\n# Exit codes: 0\n"
        )
        self.assertEqual(seen(Hdr004, text), (True, []))

    def test_each_late_field_is_reported(self):
        text = "# Exit codes: 0\n# Usage: u\n# Purpose: p\n"
        self.assertEqual(seen(Hdr004, text), (True, [(2, 1), (3, 1)]))


class Hdr005Rule(unittest.TestCase):
    def test_other_tools(self):
        text = "# pylint: disable=x\n# nolint\n# type: ignore\n# fmt: off\n"
        self.assertEqual(
            seen(Hdr005, text), (True, [(1, 1), (2, 1), (3, 1), (4, 1)])
        )

    def test_text_in_a_string_is_not_a_comment(self):
        self.assertEqual(seen(Hdr005, 'echo "# noqa"\n# note\n'), (True, []))

    def test_no_comments(self):
        self.assertEqual(seen(Hdr005, "echo a\n"), (False, []))
