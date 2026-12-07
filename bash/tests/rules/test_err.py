# python-kind: test
"""Tests for ERR-001 to ERR-007 (bashcheck/rules/err.py)."""
import unittest

from bashcheck.rules.err import Err001, Err002, Err003, Err004
from bashcheck.rules.err_recovery import Err005, Err006, Err007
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


class Err001Rule(unittest.TestCase):
    def test_strict_mode_first(self):
        self.assertEqual(
            seen(Err001, "#!/usr/bin/env bash\nset -Eeuo pipefail\n"),
            (True, []),
        )

    def test_something_else_first(self):
        self.assertEqual(
            seen(Err001, "echo a\nset -Eeuo pipefail\n"), (True, [(1, 1)])
        )

    def test_set_with_extra_word(self):
        self.assertEqual(
            seen(Err001, "set -Eeuo pipefail -x\n"), (True, [(1, 1)])
        )

    def test_library_and_empty_file_not_applicable(self):
        self.assertEqual(
            seen(Err001, "# script-kind: library\necho a\n"), (False, [])
        )
        self.assertEqual(seen(Err001, "# c\n"), (False, []))


class Err002Rule(unittest.TestCase):
    def test_options_off(self):
        self.assertEqual(
            seen(Err002, "set +e\nset +u\nset +o pipefail\n"),
            (True, [(1, 1), (2, 1), (3, 1)]),
        )

    def test_bundle(self):
        self.assertEqual(seen(Err002, "set +eu\n"), (True, [(1, 1)]))

    def test_through_a_wrapper_and_in_function(self):
        self.assertEqual(
            seen(Err002, "f() {\n  command set +e\n}\n"), (True, [(2, 3)])
        )

    def test_other_plus_options_are_fine(self):
        self.assertEqual(
            seen(Err002, "set +x\nset -e\nset -- +e\n"), (True, [])
        )

    def test_text_is_not_a_command(self):
        self.assertEqual(seen(Err002, "echo set +e\n"), (True, []))


class Err003Rule(unittest.TestCase):
    def test_each_declaration_command(self):
        self.assertEqual(
            seen(Err003, 'local a="$(x)"\ndeclare b=`y`\nreadonly c=$(z)\n'),
            (True, [(1, 7), (2, 9), (3, 10)]),
        )

    def test_plain_assignment_is_fine(self):
        self.assertEqual(seen(Err003, 'a="$(x)"\n'), (False, []))

    def test_substitution_inside_a_longer_word(self):
        self.assertEqual(
            seen(Err003, 'local a="x-$(y)-z"\n'), (True, [(1, 7)])
        )

    def test_declaration_without_value(self):
        self.assertEqual(seen(Err003, "local a\n"), (True, []))


class Err004Rule(unittest.TestCase):
    def test_added_straight_away(self):
        self.assertEqual(
            seen(Err004, 't="$(mktemp -d)"\nCLEANUP_PATHS+=("${t}")\n'),
            (True, []),
        )

    def test_different_variable_added(self):
        self.assertEqual(
            seen(Err004, 't="$(mktemp)"\nCLEANUP_PATHS+=("${u}")\n'),
            (True, [(1, 1), (2, 1)]),
        )

    def test_through_a_wrapper(self):
        self.assertEqual(
            seen(Err004, 'local t\nt="$(command mktemp)"\n'), (True, [(2, 1)])
        )

    def test_last_statement_in_block(self):
        self.assertEqual(
            seen(Err004, 'if x; then\n  t="$(mktemp)"\nfi\n'), (True, [(2, 3)])
        )

    def test_mktemp_as_text(self):
        self.assertEqual(seen(Err004, "echo mktemp\n"), (False, []))

    def test_run_log_exempt(self):
        self.assertEqual(seen(Err004, 'RUN_LOG="$(mktemp)"\n'), (True, []))


class Err005Rule(unittest.TestCase):
    def test_flags(self):
        self.assertEqual(
            seen(Err005, 'rm -rf "${a}/x" "${b:?}/y" "$c"\n'),
            (True, [(1, 9), (1, 29)]),
        )

    def test_long_option_and_separator(self):
        self.assertEqual(
            seen(Err005, 'rm --recursive -- "${a}"\n'), (True, [(1, 20)])
        )

    def test_option_value_is_not_a_target(self):
        self.assertEqual(seen(Err005, "rm -r -- /x\n"), (True, []))

    def test_other_commands_and_plain_rm(self):
        self.assertEqual(
            seen(Err005, 'rm -f "${a}"\nrmdir -p "${a}"\n'), (False, [])
        )

    def test_sudo_rm(self):
        self.assertEqual(
            seen(Err005, 'sudo rm -rf "${a}"\n'), (True, [(1, 14)])
        )


class Err006Rule(unittest.TestCase):
    def test_true_and_colon(self):
        self.assertEqual(
            seen(Err006, "a || true\nb || :\n"), (True, [(1, 6), (2, 6)])
        )

    def test_in_a_chain(self):
        self.assertEqual(seen(Err006, "a || b || true\n"), (True, [(1, 11)]))

    def test_and_list_is_fine(self):
        self.assertEqual(seen(Err006, "a && true\n"), (False, []))

    def test_other_fallback_is_fine(self):
        self.assertEqual(seen(Err006, "a || b\na || true x\n"), (True, []))

    def test_inside_a_function(self):
        self.assertEqual(
            seen(Err006, "f() {\n  a || true\n}\n"), (True, [(2, 8)])
        )


class Err007Rule(unittest.TestCase):
    def test_declared(self):
        self.assertEqual(
            seen(Err007, "echo a\ndeclare -a CLEANUP_PATHS=()\n"), (True, [])
        )

    def test_missing_reports_the_top(self):
        self.assertEqual(seen(Err007, "echo a\n"), (True, [(1, 1)]))

    def test_other_form(self):
        self.assertEqual(
            seen(Err007, "echo a\nCLEANUP_PATHS=()\n"), (True, [(2, 1)])
        )

    def test_declared_inside_a_function_is_not_at_the_top(self):
        self.assertEqual(
            seen(Err007, "f() {\n  declare -a CLEANUP_PATHS=()\n}\n"),
            (True, [(1, 1)]),
        )

    def test_library_not_applicable(self):
        self.assertEqual(
            seen(Err007, "# script-kind: library\necho a\n"), (False, [])
        )
