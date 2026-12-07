# python-kind: test
"""Tests for BAN-006 to BAN-009 (ban.py and ban_input.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""

import unittest

from bashcheck.rules.ban import Ban006, Ban007
from bashcheck.rules.ban_input import Ban008, Ban009
from tests.helpers import run_rule


class Ban006Rule(unittest.TestCase):
    """BSH-BAN-006: No `expr`, `let` or `$[ ]`."""

    def test_old_arithmetic(self):
        outcome = run_rule(Ban006, "x=$[ 1 + 2 ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 3)]),
        )

    def test_let(self):
        outcome = run_rule(Ban006, "let n=1\n")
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

    def test_expr(self):
        outcome = run_rule(Ban006, "expr 1 + 2\n")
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

    def test_expr_in_a_substitution(self):
        outcome = run_rule(Ban006, "x=$(expr 1 + 1)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 5)]),
        )

    def test_through_sudo_is_not_expr(self):
        outcome = run_rule(Ban006, "sudo expr 1\n")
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

    def test_fine(self):
        outcome = run_rule(Ban006, "echo $(( 1 + 2 ))\n(( n = 1 ))\n")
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


class Ban007Rule(unittest.TestCase):
    """Tests for BSH-BAN-007.

    No loops over command output split by the shell (`for f in $(ls)`).
    """

    def test_loop_over_ls(self):
        outcome = run_rule(Ban007, "for f in $(ls); do :; done\n")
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

    def test_quoted(self):
        outcome = run_rule(Ban007, 'for f in "$(ls)"; do :; done\n')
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

    def test_backticks(self):
        outcome = run_rule(Ban007, "for f in `ls`; do :; done\n")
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

    def test_select(self):
        outcome = run_rule(Ban007, "select f in $(ls); do break; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 13)]),
        )

    def test_in_a_longer_list(self):
        outcome = run_rule(Ban007, "for f in a $(b) c; do :; done\n")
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

    def test_fine(self):
        outcome = run_rule(Ban007, 'for f in "$@"; do :; done\n')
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


class Ban008Rule(unittest.TestCase):
    """BSH-BAN-008: `read` always has `-r`."""

    def test_no_r(self):
        outcome = run_rule(Ban008, "read x\n")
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

    def test_with_r(self):
        outcome = run_rule(Ban008, "read -r x\n")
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

    def test_bundle(self):
        outcome = run_rule(Ban008, "read -rp 'p' x\n")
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

    def test_option_value_first(self):
        outcome = run_rule(Ban008, "read -p 'p' x\n")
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

    def test_option_value_then_r(self):
        outcome = run_rule(Ban008, "read -p 'p' -r x\n")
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

    def test_ifs_prefix(self):
        outcome = run_rule(Ban008, "IFS= read x\n")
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
        outcome = run_rule(Ban008, "sudo read x\n")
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

    def test_t_takes_a_value(self):
        outcome = run_rule(Ban008, "read -t 5 x\n")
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

    def test_no_arguments(self):
        outcome = run_rule(Ban008, "read\n")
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


class Ban009Rule(unittest.TestCase):
    """BSH-BAN-009: No piping into a shell interpreter (`curl ."""

    def test_curl_to_bash(self):
        outcome = run_rule(Ban009, "curl x | bash\n")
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

    def test_through_sudo(self):
        outcome = run_rule(Ban009, "curl x | sudo bash\n")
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

    def test_middle_stage(self):
        outcome = run_rule(Ban009, "a | bash | b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 5)]),
        )

    def test_(self):
        outcome = run_rule(Ban009, "a |& bash\n")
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

    def test_not_a_shell(self):
        outcome = run_rule(Ban009, "a | cat\n")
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

    def test_shell_as_first_stage(self):
        outcome = run_rule(Ban009, "bash | a\n")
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

    def test_redirect_is_not_a_pipe(self):
        outcome = run_rule(Ban009, "bash < x\n")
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
