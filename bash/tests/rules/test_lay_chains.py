# python-kind: test
"""Tests for LAY-008 to LAY-011 (bashcheck/rules/lay_chains.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""

import unittest

from bashcheck.rules.lay_chains import Lay008, Lay009, Lay010, Lay011
from tests.helpers import run_rule


class Lay008Rule(unittest.TestCase):
    """BSH-LAY-008: Maximum `&&`/`||` list length: `max_list_chain`."""

    def test_four(self):
        outcome = run_rule(Lay008, "a && b && c && d\n")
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

    def test_three(self):
        outcome = run_rule(Lay008, "a && b && c\n")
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

    def test_mixed(self):
        outcome = run_rule(Lay008, "a && b || c && d\n")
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

    def test_pipelines_count_as_one(self):
        outcome = run_rule(Lay008, "a | b && c | d && e && f\n")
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

    def test_none(self):
        outcome = run_rule(Lay008, "echo a\n")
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


class Lay009Rule(unittest.TestCase):
    """BSH-LAY-009: Maximum pipeline stages: `max_pipeline_stages`."""

    def test_five(self):
        outcome = run_rule(Lay009, "a | b | c | d | e\n")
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

    def test_four(self):
        outcome = run_rule(Lay009, "a | b | c | d\n")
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

    def test_negated(self):
        outcome = run_rule(Lay009, "! a | b | c | d | e\n")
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

    def test_none(self):
        outcome = run_rule(Lay009, "echo a\n")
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


class Lay010Rule(unittest.TestCase):
    """BSH-LAY-010: Maximum file length: `max_file_lines`."""

    def test_401(self):
        outcome = run_rule(Lay010, ":\n" * 401)
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(401, 1)]),
        )

    def test_400(self):
        outcome = run_rule(Lay010, ":\n" * 400)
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
        outcome = run_rule(Lay010, "")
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


class Lay011Rule(unittest.TestCase):
    """Tests for BSH-LAY-011.

    Each `case` pattern is on its own line, its body is indented two
    spaces, and `;;` is on its own line.
    """

    def test_fine(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b\n    ;;\nesac\n")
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

    def test_body_on_the_pattern_line(self):
        outcome = run_rule(Lay011, "case x in\n  a) b\n    ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_terminator_after_the_body(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_all_on_one_line(self):
        outcome = run_rule(Lay011, "case x in\n  a) b ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_empty_branch(self):
        outcome = run_rule(Lay011, "case x in\n  a) ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_last_branch_without(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b\nesac\n")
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

    def test_no_case(self):
        outcome = run_rule(Lay011, "echo a\n")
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
