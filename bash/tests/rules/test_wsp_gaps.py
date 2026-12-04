# python-kind: test
"""Tests for WSP-005 and WSP-006 (bashcheck/rules/wsp_gaps.py)."""

import unittest

from bashcheck.rules.wsp_gaps import Wsp005, Wsp006
from tests.helpers import run_rule


class Wsp005Rule(unittest.TestCase):
    """Tests for BSH-WSP-005.

    One space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`.
    """

    def test_(self):
        outcome = run_rule(Wsp005, "((x + 1))\n")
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

    def test_command_substitution(self):
        outcome = run_rule(Wsp005, "x=$( echo a )\n")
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

    def test_two_spaces(self):
        outcome = run_rule(Wsp005, "[[  -z x ]]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 4)]),
        )

    def test_none(self):
        # `[[x]]` is a command, not a test: there is no space after `[[`
        outcome = run_rule(Wsp005, "[[x]]\n")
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

    def test_function_head(self):
        outcome = run_rule(Wsp005, "f () {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_function_brace(self):
        outcome = run_rule(Wsp005, "f(){\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 4)]),
        )

    def test_correct_forms(self):
        outcome = run_rule(
            Wsp005, "[[ -z x ]]\n(( x + 1 ))\nx=$(echo a)\nf() {\n  :\n}\n"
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

    def test_arithmetic_expansion(self):
        outcome = run_rule(Wsp005, "echo $((x))\n")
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

    def test_group(self):
        outcome = run_rule(Wsp005, "{ a;}\n")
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

    def test_one_line_subshell(self):
        outcome = run_rule(Wsp005, "( a )\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_subshell_starting_with(self):
        outcome = run_rule(Wsp005, "x=$( (a) )\n")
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

    def test_multi_line(self):
        outcome = run_rule(Wsp005, "x=$(\n  echo a\n)\n")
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


class Wsp006Rule(unittest.TestCase):
    """Tests for BSH-WSP-006.

    One space either side of `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`.
    """

    def test_pipe(self):
        outcome = run_rule(Wsp006, "a|b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_redirect(self):
        outcome = run_rule(Wsp006, "echo a>f\n")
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

    def test_heredoc_delimiter(self):
        outcome = run_rule(Wsp006, "cat << 'EOF'\nx\nEOF\n")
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

    def test_correct(self):
        outcome = run_rule(
            Wsp006, "a | b\necho a > f\ncat <<'EOF'\nx\nEOF\na 2>&1\n"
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

    def test_fd_form_spaced(self):
        # the file does not parse, so there is nothing for the rule to
        # look at
        outcome = run_rule(Wsp006, "a 2> &1\n")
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

    def test_here_string(self):
        outcome = run_rule(Wsp006, "cat <<<x\n")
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

    def test_and_list(self):
        outcome = run_rule(Wsp006, "a&&b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_case_pattern_bar_is_008_s(self):
        outcome = run_rule(Wsp006, "case x in\n  a|b)\n    :\n    ;;\nesac\n")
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

    def test_arithmetic_comparison(self):
        outcome = run_rule(Wsp006, "(( $#> 0 ))\n")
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

    def test_inside_a_string(self):
        outcome = run_rule(Wsp006, 'echo "a|b"\n')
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

    def test_end_of_line(self):
        outcome = run_rule(Wsp006, "a |\n  b\n")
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
