# python-kind: test
"""Tests for SUB-001 to SUB-005 (bashcheck/rules/sub.py)."""
import unittest

from bashcheck.canonical import BLOCKS
from bashcheck.rules.sub import Sub001, Sub002, Sub003, Sub004, Sub005
from tests.helpers import run_rule

TRAP_ERR = BLOCKS["trap-err"].strip() + "\n"
TRAP_EXIT = BLOCKS["trap-exit"].strip() + "\n"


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


class Sub001Rule(unittest.TestCase):
    def test_cd_through_command(self):
        self.assertEqual(seen(Sub001, "command cd /x\n"), (True, [(1, 1)]))

    def test_cd_in_backticks_is_a_substitution(self):
        self.assertEqual(seen(Sub001, "x=`cd /x && pwd`\n"), (True, []))

    def test_cd_in_a_group_inside_a_subshell(self):
        self.assertEqual(seen(Sub001, "( { cd /x; } )\n"), (True, []))

    def test_cd_as_text(self):
        self.assertEqual(seen(Sub001, "echo cd\n"), (False, []))


class Sub002Rule(unittest.TestCase):
    def test_deep_nesting_reports_each_inner_group(self):
        self.assertEqual(
            seen(Sub002, "( ( ( a ) ) )\n"), (True, [(1, 3), (1, 5)])
        )

    def test_substitution_between_groups_resets_the_context(self):
        self.assertEqual(seen(Sub002, "( x=$( (a) ) )\n"), (True, []))

    def test_arithmetic_is_not_a_group(self):
        self.assertEqual(seen(Sub002, "( (( i++ )) )\n"), (True, []))

    def test_none(self):
        self.assertEqual(seen(Sub002, "echo\n"), (False, []))


class Sub003Rule(unittest.TestCase):
    def test_wait_as_a_while_condition(self):
        text = (
            "f() {\n  local pid\n\n  cmd &\n  pid=$!\n  while wait "
            '"${pid}"; do\n    :\n  done\n}\n'
        )
        self.assertEqual(seen(Sub003, text), (True, []))

    def test_pid_declared_after_the_job(self):
        text = (
            'f() {\n  cmd &\n  local pid\n  pid=$!\n  wait "${pid}" '
            "|| die 1 x\n}\n"
        )
        self.assertEqual(seen(Sub003, text), (True, [(2, 3)]))

    def test_wait_for_another_job_does_not_count(self):
        text = (
            "f() {\n  local pid\n\n  cmd &\n  pid=$!\n  wait "
            '"${other}" || die 1 x\n}\n'
        )
        self.assertEqual(seen(Sub003, text), (True, [(4, 3)]))

    def test_coproc(self):
        self.assertEqual(seen(Sub003, "coproc cmd\n"), (True, [(1, 1)]))

    def test_nothing_in_the_file(self):
        self.assertEqual(seen(Sub003, "echo a\n"), (False, []))


class Sub004Rule(unittest.TestCase):
    def test_both_traps_in_place(self):
        text = "f() {\n  :\n}\n" + TRAP_ERR + TRAP_EXIT + 'main "$@"\n'
        self.assertEqual(seen(Sub004, text), (True, []))

    def test_traps_after_main(self):
        text = "f() {\n  :\n}\n" + TRAP_EXIT + 'main "$@"\n' + TRAP_ERR
        self.assertEqual(seen(Sub004, text), (True, [(6, 1)]))

    def test_no_traps_at_all(self):
        self.assertEqual(seen(Sub004, "echo a\n"), (True, [(1, 1)]))

    def test_trap_with_a_different_handler(self):
        self.assertEqual(
            seen(Sub004, "f() {\n  :\n}\ntrap other EXIT\n"),
            (True, [(4, 1), (1, 1)]),
        )


class Sub005Rule(unittest.TestCase):
    def test_exec_with_a_wrapper(self):
        self.assertEqual(seen(Sub005, "env A=1 exec cmd\n"), (True, [(1, 1)]))

    def test_name_as_text(self):
        self.assertEqual(seen(Sub005, "echo exec\n"), (False, []))

    def test_exec_inside_a_branch_of_main_is_not_last(self):
        text = "main() {\n  if x; then\n    exec cmd\n  fi\n}\n"
        self.assertEqual(seen(Sub005, text), (True, [(3, 5)]))
