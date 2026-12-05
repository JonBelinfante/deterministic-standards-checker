# python-kind: test
"""Tests for CLI-001 to CLI-009 (bashcheck/rules/cli.py)."""
import unittest

from bashcheck.rules.cli import Cli001, Cli002, Cli003
from bashcheck.rules.cli_exits import Cli004, Cli005
from bashcheck.rules.cli_options import (
    LONG_OPTION,
    Cli006,
    Cli007,
    Cli008,
    Cli009,
)
from tests.helpers import run_rule
from tests.lower_snake_support import short_long_options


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


def main_with(branches):
    """Return a script whose main loop has these case branches.

    Args:
        branches: The text of the case branches.

    Returns:
        The script text.
    """
    return (
        'main() {\n  while (( $# > 0 )); do\n    case "${1}" in\n'
        + branches
        + "    esac\n  done\n}\n"
    )


class Cli001Rule(unittest.TestCase):
    def test_extra_command_between_usage_and_return(self):
        text = main_with(
            "      -h | --help)\n        usage\n        log INFO "
            "x\n        return 0\n        ;;\n"
        )
        self.assertEqual(seen(Cli001, text), (True, [(4, 7)]))

    def test_order_of_the_two_patterns_does_not_matter(self):
        text = main_with(
            "      --help | -h)\n        usage\n        return 0\n        ;;\n"
        )
        self.assertEqual(seen(Cli001, text), (True, []))

    def test_no_main(self):
        self.assertEqual(seen(Cli001, "echo a\n"), (False, []))


class Cli002Rule(unittest.TestCase):
    def test_arithmetic_condition_spelled_differently(self):
        text = (
            'main() {\n  while (( $# > 0 )); do\n    case "${1}" in\n '
            "     *)\n        shift\n        ;;\n    esac\n  done\n}\n"
        )
        self.assertEqual(seen(Cli002, text), (True, []))
        self.assertEqual(
            seen(Cli002, text.replace("$# > 0", "$# != 0")), (True, [(1, 1)])
        )

    def test_other_statement_in_the_loop(self):
        text = (
            "main() {\n  while (( $# > 0 )); do\n    log INFO x\n    "
            'case "${1}" in\n      *)\n        shift\n        ;;\n    '
            "esac\n  done\n}\n"
        )
        self.assertEqual(seen(Cli002, text), (True, [(1, 1)]))

    def test_getopts_outside_main(self):
        self.assertEqual(
            seen(Cli002, "f() {\n  getopts x o\n}\nmain() {\n  :\n}\n"),
            (True, [(2, 3), (4, 1)]),
        )


class Cli003Rule(unittest.TestCase):
    def test_no_case(self):
        self.assertEqual(seen(Cli003, "main() {\n  :\n}\n"), (False, []))


class Cli004Rule(unittest.TestCase):
    def test_message_must_be_literal(self):
        text = main_with(
            "      --keep)\n        (( $# >= 2 )) || die 2 "
            '"${x}"\n        k="${2}"\n        ;;\n'
        )
        self.assertEqual(seen(Cli004, text), (True, [(5, 9)]))

    def test_flag_without_a_value_needs_no_check(self):
        self.assertEqual(
            seen(
                Cli004,
                main_with(
                    "      --verbose)\n        v=1\n        "
                    "shift\n        ;;\n"
                ),
            ),
            (False, []),
        )

    def test_default_value_form(self):
        text = main_with(
            "      --keep)\n        (( $# >= 2 )) || die 2 'needs "
            """a value'\n        k="${2:-}"\n        ;;\n"""
        )
        self.assertEqual(seen(Cli004, text), (True, []))


class Cli005Rule(unittest.TestCase):
    def test_bare_return_and_exit(self):
        self.assertEqual(seen(Cli005, "f() {\n  return\n}\n"), (True, []))

    def test_constant_with_a_number_inside_a_longer_number(self):
        self.assertEqual(
            seen(Cli005, "# Exit codes: 0 ok, 13 other\nreadonly EXIT_X=3\n"),
            (True, [(2, 10)]),
        )

    def test_exit_status_variable_outside_die(self):
        self.assertEqual(
            seen(Cli005, 'f() {\n  exit "${status}"\n}\n'), (True, [(2, 8)])
        )


class Cli006Rule(unittest.TestCase):
    def test_end_run_log_may_say_where_the_log_is(self):
        text = "end_run_log() {\n  printf 'log: %s\\n' \"${RUN_LOG}\" >&2\n}\n"
        self.assertEqual(seen(Cli006, text), (True, []))
        self.assertEqual(
            seen(Cli006, text.replace("end_run_log", "report_log")),
            (True, [(2, 35)]),
        )

    def test_two_to_one_is_not_stderr_output(self):
        self.assertEqual(seen(Cli006, "cmd 2>&1\n"), (False, []))

    def test_appending_to_dev_stderr(self):
        self.assertEqual(
            seen(Cli006, "echo x >> /dev/stderr\n"), (True, [(1, 8)])
        )


class Cli007Rule(unittest.TestCase):
    def test_the_pattern_accepts_exactly_the_long_options(self):
        for option, expected in short_long_options():
            self.assertEqual(bool(LONG_OPTION.match(option)), expected, option)

    def test_exit_in_a_subshell(self):
        self.assertEqual(seen(Cli007, "( exit 1 )\n"), (True, [(1, 3)]))

    def test_version_guard_is_allowed(self):
        text = (
            "if (( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] < 500 "
            ")); then\n  exit 1\nfi\n"
        )
        self.assertEqual(seen(Cli007, text), (True, []))


class Cli008Rule(unittest.TestCase):
    def test_two_short_forms(self):
        text = main_with("      -k | -K | --keep)\n        k=1\n        ;;\n")
        self.assertEqual(seen(Cli008, text), (True, [(4, 7)]))

    def test_two_long_forms_are_fine(self):
        self.assertEqual(
            seen(
                Cli008,
                main_with(
                    "      --keep | --retain)\n        k=1\n        ;;\n"
                ),
            ),
            (True, []),
        )

    def test_digits_in_words(self):
        self.assertEqual(
            seen(
                Cli008,
                main_with("      --utf8-mode)\n        k=1\n        ;;\n"),
            ),
            (True, []),
        )


class Cli009Rule(unittest.TestCase):
    SCRIPT_NAME = 'readonly SCRIPT_NAME="${0##*/}"\n'

    def test_library_not_applicable(self):
        self.assertEqual(
            seen(Cli009, "# script-kind: library\necho a\n"), (False, [])
        )

    def test_missing_functions_are_left_to_stx_004(self):
        self.assertEqual(seen(Cli009, self.SCRIPT_NAME), (True, []))

    def test_usage_with_a_second_command(self):
        text = (
            self.SCRIPT_NAME + "usage() {\n  cat <<'USAGE'\nx\nUSAGE\n  :\n}\n"
        )
        self.assertEqual(seen(Cli009, text), (True, [(2, 1)]))

    def test_usage_written_as_a_subshell(self):
        text = self.SCRIPT_NAME + "usage() (\n  cat <<'USAGE'\nx\nUSAGE\n)\n"
        details = [
            finding.detail for finding in run_rule(Cli009, text).findings
        ]
        self.assertEqual(
            details,
            ["`usage` is not one `cat` of a quoted `USAGE` here-document"],
        )

    def test_usage_with_an_unquoted_delimiter(self):
        text = self.SCRIPT_NAME + "usage() {\n  cat <<USAGE\nx\nUSAGE\n}\n"
        self.assertEqual(seen(Cli009, text), (True, [(2, 1)]))
