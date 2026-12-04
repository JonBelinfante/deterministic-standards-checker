# python-kind: test
"""Tests for BAN-001 to BAN-005 (bashcheck/rules/ban.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""

import unittest

from bashcheck.rules.ban import Ban001, Ban002, Ban003, Ban004, Ban005
from tests.helpers import run_rule


class Ban001Rule(unittest.TestCase):
    """BSH-BAN-001: No `eval`."""

    def test_eval(self):
        outcome = run_rule(Ban001, 'eval "$x"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban001, "sudo eval x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_through_env(self):
        outcome = run_rule(Ban001, "env A=1 eval x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_as_text(self):
        outcome = run_rule(Ban001, "echo eval\n")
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

    def test_quoted_command_word(self):
        outcome = run_rule(Ban001, '"eval" x\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_no_statements(self):
        outcome = run_rule(Ban001, "# c\n")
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


class Ban002Rule(unittest.TestCase):
    """BSH-BAN-002: No backtick command substitution."""

    def test_backticks(self):
        outcome = run_rule(Ban002, "echo `date`\n")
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

    def test_in_a_string(self):
        outcome = run_rule(Ban002, 'echo "`date`"\n')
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

    def test_in_a_here_document(self):
        outcome = run_rule(Ban002, "cat <<EOF\n`date`\nEOF\n")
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

    def test_in_arithmetic(self):
        outcome = run_rule(Ban002, "echo $(( `date` ))\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_none(self):
        outcome = run_rule(Ban002, "echo $(date)\n")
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


class Ban003Rule(unittest.TestCase):
    """BSH-BAN-003: No `[ ]` or `test`."""

    def test_(self):
        outcome = run_rule(Ban003, "[ -n x ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_test(self):
        outcome = run_rule(Ban003, "test -n x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_is_fine(self):
        outcome = run_rule(Ban003, "[[ -n x ]]\n")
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

    def test_through_sudo(self):
        outcome = run_rule(Ban003, "sudo [ x ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_as_an_argument(self):
        outcome = run_rule(Ban003, "echo [ x ]\n")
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


class Ban004Rule(unittest.TestCase):
    """BSH-BAN-004: No `function` keyword."""

    def test_function_keyword(self):
        outcome = run_rule(Ban004, "function f { :; }\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_with_parentheses(self):
        outcome = run_rule(Ban004, "function g() { :; }\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_plain(self):
        outcome = run_rule(Ban004, "h() { :; }\n")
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


class Ban005Rule(unittest.TestCase):
    """BSH-BAN-005: Use `source`, not `.`."""

    def test_dot(self):
        outcome = run_rule(Ban005, ". x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_unquoted_path(self):
        outcome = run_rule(Ban005, "source x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_quoted_path(self):
        outcome = run_rule(Ban005, 'source "x"\n')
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

    def test_single_quoted_path(self):
        outcome = run_rule(Ban005, "source 'x'\n")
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

    def test_path_with_an_expansion_outside_the_quotes(self):
        outcome = run_rule(Ban005, 'source "$d"/x\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_quoted_expansion(self):
        outcome = run_rule(Ban005, 'source "${d}/x"\n')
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

    def test_no_path(self):
        outcome = run_rule(Ban005, "source\n")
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

    def test_through_sudo(self):
        outcome = run_rule(Ban005, "sudo source x\n")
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
