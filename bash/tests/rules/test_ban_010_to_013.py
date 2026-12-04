# python-kind: test
"""Tests for BAN-010 to BAN-013 (bashcheck/rules/ban_input.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""

import unittest

from bashcheck.rules.ban_input import Ban010, Ban011, Ban012, Ban013
from tests.helpers import run_rule


class Ban010Rule(unittest.TestCase):
    """Tests for BSH-BAN-010.

    No indirect expansion (`${!name}`) and no namerefs (`declare -n`,
    `local -n`).
    """

    def test_indirect(self):
        outcome = run_rule(Ban010, 'echo "${!x}"\n')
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

    def test_indices(self):
        outcome = run_rule(Ban010, 'echo "${!arr[@]}"\n')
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

    def test_prefix_names(self):
        outcome = run_rule(Ban010, 'echo "${!prefix*}"\n')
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

    def test_with_a_default(self):
        outcome = run_rule(Ban010, 'echo "${!x:-d}"\n')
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

    def test_declare_n(self):
        outcome = run_rule(Ban010, "declare -n r=x\n")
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

    def test_local_n(self):
        outcome = run_rule(Ban010, "local -n r\n")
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

    def test_combined(self):
        outcome = run_rule(Ban010, "declare -rn r\n")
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

    def test_declare_a(self):
        outcome = run_rule(Ban010, "declare -a x\n")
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

    def test_length(self):
        outcome = run_rule(Ban010, 'echo "${#x}"\n')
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


class Ban011Rule(unittest.TestCase):
    """BSH-BAN-011: Use `command -v`, not `which`."""

    def test_which(self):
        outcome = run_rule(Ban011, "which ls\n")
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

    def test_command_v(self):
        outcome = run_rule(Ban011, "command -v ls\n")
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

    def test_through_command(self):
        outcome = run_rule(Ban011, "command which ls\n")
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

    def test_in_a_substitution(self):
        outcome = run_rule(Ban011, "x=$(which y)\n")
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


class Ban012Rule(unittest.TestCase):
    """BSH-BAN-012: `echo` takes no options and only literal text."""

    def test_no_arguments(self):
        outcome = run_rule(Ban012, "echo\n")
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

    def test_text(self):
        outcome = run_rule(Ban012, "echo hi\n")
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

    def test_option(self):
        outcome = run_rule(Ban012, "echo -n hi\n")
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

    def test_expansion(self):
        outcome = run_rule(Ban012, 'echo "$x"\n')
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

    def test_quoted_text(self):
        outcome = run_rule(Ban012, 'echo "a"\n')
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
        outcome = run_rule(Ban012, "sudo echo x\n")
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

    def test_substitution(self):
        outcome = run_rule(Ban012, "echo $(cmd)\n")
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


class Ban013Rule(unittest.TestCase):
    """BSH-BAN-013: No `sh -c` or `bash -c` with a command string."""

    def test_c(self):
        outcome = run_rule(Ban013, "bash -c 'x'\n")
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

    def test_sh_c(self):
        outcome = run_rule(Ban013, "sh -c x\n")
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

    def test_bundle(self):
        outcome = run_rule(Ban013, "bash -lc x\n")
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

    def test_script(self):
        outcome = run_rule(Ban013, "bash script.sh\n")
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
        outcome = run_rule(Ban013, "sudo bash -c x\n")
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

    def test_norc(self):
        outcome = run_rule(Ban013, "bash --norc -c x\n")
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

    def test_option_after_the_script_belongs_to_the_script(self):
        for text in (
            'bash ./tool.sh --flag -c "text"\n',
            'bash "${tool}" --flag -c x\n',
            "bash -- ./tool.sh -c x\n",
            "bash -o pipefail ./tool.sh -c x\n",
            "sudo bash ./tool.sh -c x\n",
        ):
            with self.subTest(text=text):
                outcome = run_rule(Ban013, text)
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

    def test_options_that_take_a_value_are_skipped(self):
        for text in (
            "bash -o pipefail -c x\n",
            "bash -O extglob -c x\n",
            "bash --rcfile f -c x\n",
            "bash +o pipefail -c x\n",
            "bash -eo pipefail -c x\n",
            "bash -ec x\n",
            "bash -co pipefail x\n",
            'sh -c "$cmd"\n',
        ):
            with self.subTest(text=text):
                outcome = run_rule(Ban013, text)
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
