# python-kind: test
"""Tests for QUO-002 to QUO-005 (bashcheck/rules/quo.py)."""

import unittest

from bashcheck.rules.quo import Quo002, Quo003, Quo004, Quo005
from tests.helpers import run_rule


class Quo002Rule(unittest.TestCase):
    """BSH-QUO-002: Use `"$@"`."""

    def test_(self):
        outcome = run_rule(Quo002, "echo $@\n")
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

    def test_quoted_at(self):
        outcome = run_rule(Quo002, 'echo "$@"\n')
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

    def test_unquoted_star(self):
        outcome = run_rule(Quo002, "echo $*\n")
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

    def test_quoted_star(self):
        outcome = run_rule(Quo002, 'echo "$*"\n')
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

    def test_braced_at(self):
        outcome = run_rule(Quo002, "echo ${@}\n")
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

    def test_in_a_substitution_inside_quotes(self):
        outcome = run_rule(Quo002, 'echo "$(f $@)"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 11)]),
        )

    def test_array(self):
        # a subscripted expansion such as ${a[@]} is not looked at
        outcome = run_rule(Quo002, 'echo "${a[@]}" ${a[@]}\n')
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

    def test_no_expansions(self):
        outcome = run_rule(Quo002, "echo a\n")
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


class Quo003Rule(unittest.TestCase):
    """Tests for BSH-QUO-003.

    Variables use braces (`"${name}"`), except positional and special
    parameters (`$1`, `$@`, `$?`, `$#`).
    """

    def test_unbraced(self):
        outcome = run_rule(Quo003, "echo $x\n")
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

    def test_braced(self):
        outcome = run_rule(Quo003, 'echo "${x}"\n')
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

    def test_positional_and_special(self):
        outcome = run_rule(Quo003, 'echo "$1" "$@" "$#" "$?"\n')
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

    def test_(self):
        outcome = run_rule(Quo003, "echo $_\n")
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

    def test_in_arithmetic(self):
        outcome = run_rule(Quo003, "echo $((x + $y))\n")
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

    def test_in_a_for_header(self):
        outcome = run_rule(Quo003, "for ((i = 0; i < $n; i++)); do :; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 18)]),
        )

    def test_none(self):
        outcome = run_rule(Quo003, "echo a\n")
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


class Quo004Rule(unittest.TestCase):
    """Tests for BSH-QUO-004.

    Single quotes for strings with no expansion; double quotes only when
    expanding.
    """

    def test_no_expansion(self):
        outcome = run_rule(Quo004, 'echo "plain"\n')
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

    def test_single_quotes(self):
        outcome = run_rule(Quo004, "echo 'plain'\n")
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
        outcome = run_rule(Quo004, 'echo ""\n')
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

    def test_holds_a_single_quote(self):
        outcome = run_rule(Quo004, """echo "it's"\n""")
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

    def test_escaped_dollar(self):
        outcome = run_rule(Quo004, 'echo "cost \\$5"\n')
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

    def test_expands(self):
        outcome = run_rule(Quo004, 'echo "a $x"\n')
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

    def test_none(self):
        outcome = run_rule(Quo004, "echo a\n")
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


class Quo005Rule(unittest.TestCase):
    """Tests for BSH-QUO-005.

    The right-hand side of `=~` is an unquoted expansion of a `readonly`
    pattern constant (`[[ "${v}" =~ ${INTEGER_PATTERN} ]]`), never an
    inline literal.
    """

    def test_constant(self):
        outcome = run_rule(Quo005, "readonly P='^a$'\n[[ $v =~ ${P} ]]\n")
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

    def test_inline_literal(self):
        outcome = run_rule(Quo005, "[[ $v =~ ^a$ ]]\n")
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

    def test_quoted_constant(self):
        outcome = run_rule(Quo005, 'readonly P=x\n[[ $v =~ "${P}" ]]\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 10)]),
        )

    def test_not_readonly(self):
        outcome = run_rule(Quo005, "P=x\n[[ $v =~ ${P} ]]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 10)]),
        )

    def test_no_match_test(self):
        outcome = run_rule(Quo005, "[[ -n x ]]\n")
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
