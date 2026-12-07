# python-kind: test
"""Tests for LAY-001 and LAY-002 (bashcheck/rules/lay.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""

import unittest

from bashcheck.rules.lay import Lay001, Lay002
from tests.helpers import run_rule


class Lay001Rule(unittest.TestCase):
    """BSH-LAY-001: Indent with spaces."""

    def test_tab(self):
        outcome = run_rule(Lay001, "f() {\n\t:\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 1)]),
        )

    def test_tab_in_string(self):
        outcome = run_rule(Lay001, 'echo "a\tb"\n')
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

    def test_tab_in_heredoc(self):
        outcome = run_rule(Lay001, "cat <<EOF\n\tx\nEOF\n")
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

    def test_tab_before_the_terminator_of(self):
        outcome = run_rule(Lay001, "cat <<-EOF\n\tx\n\tEOF\n")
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

    def test_tab_inline(self):
        outcome = run_rule(Lay001, "echo a\tb\n")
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

    def test_spaces(self):
        outcome = run_rule(Lay001, "f() {\n  :\n}\n")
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

    def test_empty(self):
        outcome = run_rule(Lay001, "")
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


class Lay002Rule(unittest.TestCase):
    """Tests for BSH-LAY-002.

    Top-level groups are separated by exactly one blank line, and there
    is none inside a group.
    """

    def test_functions_touching(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(4, 1)]),
        )

    def test_functions_separated(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n\ng() {\n  :\n}\n")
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

    def test_two_blanks(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n\n\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(6, 1)]),
        )

    def test_comment_belongs_below(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n# about g\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(5, 1)]),
        )

    def test_env_then_constant(self):
        outcome = run_rule(Lay002, 'readonly A="${A:-1}"\nreadonly B=2\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 1)]),
        )

    def test_env_block(self):
        outcome = run_rule(
            Lay002, 'readonly A="${A:-1}"\nreadonly B="${B:-2}"\n'
        )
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

    def test_blank_inside_a_group(self):
        outcome = run_rule(
            Lay002, 'readonly A="${A:-1}"\n\nreadonly B="${B:-2}"\n'
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(3, 1)]),
        )

    def test_traps_and_entry(self):
        outcome = run_rule(Lay002, 'trap f EXIT\nmain "$@"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 1)]),
        )

    def test_guard_then_set(self):
        outcome = run_rule(
            Lay002,
            "if (( BASH_VERSINFO[0] < 4 )); then\n  exit 1\nfi\nset -e\n",
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(4, 1)]),
        )

    def test_one_statement(self):
        outcome = run_rule(Lay002, "echo a\n")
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

    def test_state(self):
        outcome = run_rule(
            Lay002, "declare RUN_LOG=''\ndeclare -a CLEANUP_PATHS=()\n"
        )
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
