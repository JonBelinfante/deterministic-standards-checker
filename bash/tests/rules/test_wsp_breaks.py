# python-kind: test
"""Tests for WSP-003 and WSP-007 (bashcheck/rules/wsp_breaks.py)."""

import unittest

from bashcheck.rules.wsp_breaks import Wsp003, Wsp007
from tests.helpers import run_rule


class Wsp003Rule(unittest.TestCase):
    """Tests for BSH-WSP-003.

    No run of two or more spaces between tokens, apart from indentation.
    """

    def test_extra_space(self):
        outcome = run_rule(Wsp003, "echo a  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_padding(self):
        outcome = run_rule(Wsp003, "echo   a\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 6)]),
        )

    def test_single_spaces(self):
        outcome = run_rule(Wsp003, "echo a b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_tab(self):
        outcome = run_rule(Wsp003, "echo a\tb\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 7)]),
        )

    def test_before_comment_is_004_s(self):
        outcome = run_rule(Wsp003, "echo a  # c\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_in_string(self):
        outcome = run_rule(Wsp003, 'echo "a  b"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_around_pipe_is_006_s(self):
        outcome = run_rule(Wsp003, "a  |  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_before_a_redirection_is_not_this_rules(self):
        outcome = run_rule(Wsp003, "echo a  >f\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_indentation_is_not_a_run(self):
        outcome = run_rule(Wsp003, "f() {\n    echo a\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_after_continuation(self):
        outcome = run_rule(Wsp003, "echo a \\\n    b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_in_command_substitution(self):
        outcome = run_rule(Wsp003, "x=$(echo a  b)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 12)]),
        )

    def test_in_array_is_007_s(self):
        outcome = run_rule(Wsp003, "a=(1  2)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Wsp007Rule(unittest.TestCase):
    """Tests for BSH-WSP-007.

    A line-continuation backslash has one space before it and nothing
    after it.
    """

    def test_none_before(self):
        outcome = run_rule(Wsp007, "echo a\\\n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 7)]),
        )

    def test_two_before(self):
        outcome = run_rule(Wsp007, "echo a  \\\n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 9)]),
        )

    def test_space_after(self):
        outcome = run_rule(Wsp007, "echo a \\ \n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_fine(self):
        outcome = run_rule(Wsp007, "echo a \\\n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_escaped_backslash(self):
        outcome = run_rule(Wsp007, "echo a \\\\\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (False, []),
        )

    def test_in_comment(self):
        outcome = run_rule(Wsp007, "# a \\\necho a\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (False, []),
        )

    def test_in_string(self):
        outcome = run_rule(Wsp007, 'echo "a \\\nb"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )
