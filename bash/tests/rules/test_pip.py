# python-kind: test
"""Tests for PIP-001, 002, 004, 005, 006 (bashcheck/rules/pip.py)."""
import unittest

from bashcheck.rules.pip import Pip001, Pip002, Pip004, Pip005, Pip006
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


class Pip001Rule(unittest.TestCase):
    def test_indented_block(self):
        text = "f() {\n  a |\n    b |\n    c\n}\n"
        self.assertEqual(seen(Pip001, text), (True, []))

    def test_first_stage_indent_is_the_base(self):
        text = "f() {\n  a |\n  b |\n  c\n}\n"
        self.assertEqual(seen(Pip001, text), (True, [(3, 3)]))

    def test_comment_after_the_pipe_is_fine(self):
        self.assertEqual(seen(Pip001, "a | # first\n  b |\n  c\n"), (True, []))

    def test_two_stages_never_fail(self):
        self.assertEqual(seen(Pip001, "a |\n      b\n"), (False, []))

    def test_one_fault_per_pipeline(self):
        self.assertEqual(seen(Pip001, "a | b | c | d\n"), (True, [(1, 3)]))


class Pip002Rule(unittest.TestCase):
    def test_or_then_and_is_fine(self):
        self.assertEqual(seen(Pip002, "a || b && c\n"), (True, []))

    def test_inside_a_function(self):
        self.assertEqual(
            seen(Pip002, "f() {\n  a && b || c\n}\n"), (True, [(2, 10)])
        )

    def test_no_chain(self):
        self.assertEqual(seen(Pip002, "a\n"), (False, []))


class Pip004Rule(unittest.TestCase):
    def test_through_a_wrapper(self):
        self.assertEqual(seen(Pip004, "sudo xargs rm\n"), (True, [(1, 1)]))

    def test_name_as_text(self):
        self.assertEqual(seen(Pip004, "echo xargs\n"), (True, []))


class Pip005Rule(unittest.TestCase):
    def test_cat_with_an_option_is_not_a_plain_read(self):
        self.assertEqual(seen(Pip005, "cat -n f | sort\n"), (True, []))

    def test_cat_not_first(self):
        self.assertEqual(seen(Pip005, "a | cat f\n"), (True, []))


class Pip006Rule(unittest.TestCase):
    def test_for_and_while_stages(self):
        text = (
            "a | for x in 1; do\n  :\ndone\nb | while read -r l; do\n "
            " :\ndone\n"
        )
        self.assertEqual(seen(Pip006, text), (True, [(1, 5), (4, 5)]))

    def test_output_process_substitution(self):
        self.assertEqual(
            seen(Pip006, "tee >(a) > /dev/null\n"), (True, [(1, 5)])
        )

    def test_no_pipelines(self):
        self.assertEqual(seen(Pip006, "echo\n"), (False, []))
