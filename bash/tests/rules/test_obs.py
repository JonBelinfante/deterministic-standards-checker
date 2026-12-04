# python-kind: test
"""Tests for OBS-001 to OBS-007 (bashcheck/rules/obs.py)."""
import unittest

from bashcheck.canonical import BLOCKS
from bashcheck.rules.obs import Obs001, Obs002, Obs003
from bashcheck.rules.obs_traps import Obs004, Obs005, Obs006, Obs007, Obs008
from tests.helpers import run_rule

START = BLOCKS["start_run_log"].strip() + "\n"
TRAP = BLOCKS["trap-err"].strip() + "\n"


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


class Obs001Rule(unittest.TestCase):
    CALL = 'start_run_log "$@"'
    LINES_BEFORE_MAIN = START.count("\n")  # the line before `main() {`

    def test_first_statement(self):
        text = (
            START
            + "main() {\n  local a\n  "
            + self.CALL
            + "\n  require_commands x\n}\n"
        )
        self.assertEqual(seen(Obs001, text), (True, []))

    def test_straight_after_require_commands_is_reported(self):
        text = (
            START
            + "main() {\n  local a\n  require_commands x\n  "
            + self.CALL
            + "\n}\n"
        )
        self.assertEqual(
            seen(Obs001, text), (True, [(self.LINES_BEFORE_MAIN + 3, 3)])
        )

    def test_after_other_statements_is_reported(self):
        text = START + "main() {\n  parse\n  " + self.CALL + "\n}\n"
        self.assertEqual(
            seen(Obs001, text), (True, [(self.LINES_BEFORE_MAIN + 2, 3)])
        )

    def test_never_called(self):
        self.assertEqual(
            seen(Obs001, START + "main() {\n  require_commands x\n}\n"),
            (True, [(self.LINES_BEFORE_MAIN + 2, 3)]),
        )

    def test_the_call_passes_the_arguments_and_nothing_else(self):
        for call in (
            "start_run_log x",
            "start_run_log",
            'start_run_log "$@" x',
            "start_run_log '$@'",
            "start_run_log $@",
        ):
            with self.subTest(call=call):
                self.assertEqual(
                    seen(Obs001, START + "main() {\n  " + call + "\n}\n"),
                    (True, [(self.LINES_BEFORE_MAIN + 2, 3)]),
                )

    def test_no_main_and_no_function(self):
        self.assertEqual(seen(Obs001, "echo a\n"), (False, []))


class Obs002Rule(unittest.TestCase):
    def test_assignment_in_start_run_log_only(self):
        text = (
            "declare RUN_LOG=''\nstart_run_log() {\n  "
            'RUN_LOG="$(mktemp)"\n}\n'
        )
        self.assertEqual(seen(Obs002, text), (True, []))

    def test_assigned_by_a_declaration_elsewhere(self):
        self.assertEqual(
            seen(Obs002, "declare RUN_LOG=''\nf() {\n  local RUN_LOG=x\n}\n"),
            (True, [(3, 9)]),
        )

    def test_not_declared(self):
        self.assertEqual(seen(Obs002, "f() {\n  :\n}\n"), (True, [(1, 1)]))

    def test_other_name_is_fine(self):
        self.assertEqual(
            seen(Obs002, "declare RUN_LOG=''\nRUN_LOG_DIR=x\n"), (True, [])
        )


class Obs003Rule(unittest.TestCase):
    def test_message_word_count(self):
        self.assertEqual(seen(Obs003, "log INFO a b\n"), (True, [(1, 1)]))

    def test_quoted_level(self):
        self.assertEqual(seen(Obs003, "log 'WARN' x\n"), (True, []))

    def test_logger(self):
        self.assertEqual(seen(Obs003, "logger -t x y\n"), (True, [(1, 1)]))

    def test_redirect_inside_log_is_allowed(self):
        self.assertEqual(
            seen(Obs003, 'log() {\n  printf x >> "${RUN_LOG}"\n}\n'),
            (False, []),
        )

    def test_function_definition_is_not_a_call(self):
        self.assertEqual(seen(Obs003, "log() {\n  :\n}\n"), (False, []))


class Obs004Rule(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(seen(Obs004, "echo a\n" + TRAP), (True, []))

    def test_indent_and_comments_do_not_matter(self):
        self.assertEqual(
            seen(
                Obs004,
                """  trap 'on_error "${LINENO}" """
                """"${BASH_COMMAND}"' ERR # why\n""",
            ),
            (True, []),
        )

    def test_wrong_signal(self):
        self.assertEqual(
            seen(
                Obs004,
                """trap 'on_error "${LINENO}" "${BASH_COMMAND}"' EXIT\n""",
            ),
            (True, [(1, 1)]),
        )

    def test_second_trap_is_not_this_rules_business(self):
        self.assertEqual(
            seen(Obs004, TRAP + "trap cleanup EXIT\n"), (True, [])
        )


class Obs005Rule(unittest.TestCase):
    def test_after_locals(self):
        text = (
            'cleanup() {\n  local status="${?}"\n\n  end_run_log '
            '"${status}"\n}\n'
        )
        self.assertEqual(seen(Obs005, text), (True, []))

    def test_logging_the_end_directly_is_no_longer_accepted(self):
        text = (
            'cleanup() {\n  local status="${?}"\n\n  log INFO '
            '"finished with status ${status}"\n}\n'
        )
        self.assertEqual(seen(Obs005, text), (True, [(4, 3)]))

    def test_the_call_takes_the_status_and_nothing_else(self):
        for call in (
            "end_run_log",
            "end_run_log 0",
            'end_run_log "${status}" extra',
        ):
            with self.subTest(call=call):
                self.assertEqual(
                    seen(
                        Obs005,
                        "cleanup() {\n  local status=1\n\n  " + call + "\n}\n",
                    ),
                    (True, [(4, 3)]),
                )

    def test_end_run_log_must_be_the_canonical_text(self):
        text = (
            "end_run_log() {\n  :\n}\ncleanup() {\n  local "
            'status="${?}"\n\n  end_run_log "${status}"\n}\n'
        )
        self.assertEqual(seen(Obs005, text), (True, [(1, 1)]))
        self.assertEqual(
            seen(Obs005, "end_run_log() {\n  :\n}\n"), (True, [(1, 1)])
        )

    def test_no_cleanup(self):
        self.assertEqual(seen(Obs005, "echo a\n"), (False, []))


class Obs006Rule(unittest.TestCase):
    def test_function_not_called_from_main_is_not_a_work_function(self):
        self.assertEqual(
            seen(Obs006, "helper() {\n  :\n}\nmain() {\n  :\n}\n"), (False, [])
        )

    def test_called_inside_a_loop(self):
        text = "w() {\n  ls\n}\nmain() {\n  for x in a; do\n    w\n  done\n}\n"
        self.assertEqual(seen(Obs006, text), (True, [(2, 3)]))

    def test_message_must_be_literal(self):
        text = 'w() {\n  log INFO "${x}"\n}\nmain() {\n  w\n}\n'
        self.assertEqual(seen(Obs006, text), (True, [(2, 3)]))

    def test_require_and_check_functions_are_excluded(self):
        self.assertEqual(
            seen(Obs006, "require_x() {\n  :\n}\nmain() {\n  require_x\n}\n"),
            (False, []),
        )


class Obs007Rule(unittest.TestCase):
    def test_secret_names_in_any_case(self):
        self.assertEqual(
            seen(Obs007, 'log INFO "${Api_Key}"\n'), (True, [(1, 11)])
        )

    def test_names_that_merely_contain_the_word(self):
        self.assertEqual(
            seen(Obs007, 'log INFO "$tokenizer"\n'), (True, [(1, 11)])
        )

    def test_the_name_not_the_value_is_fine(self):
        self.assertEqual(
            seen(Obs007, 'log INFO "reading the password file"\n'), (True, [])
        )

    def test_other_commands_are_not_log_messages(self):
        self.assertEqual(seen(Obs007, 'echo "$password"\n'), (False, []))


class Obs008Rule(unittest.TestCase):
    TRAPS = BLOCKS["trap-err"].strip() + "\ntrap cleanup EXIT\n"
    MAIN = 'main "$@"\n'

    def test_the_call_between_the_traps_and_main(self):
        self.assertEqual(
            seen(Obs008, self.TRAPS + "\ntrap_signals\n\n" + self.MAIN),
            (True, []),
        )

    def test_no_call_is_reported_at_main(self):
        self.assertEqual(
            seen(Obs008, self.TRAPS + "\n" + self.MAIN), (True, [(4, 1)])
        )

    def test_no_main_and_no_call_is_reported_at_the_start(self):
        self.assertEqual(seen(Obs008, "echo a\n"), (True, [(1, 1)]))

    def test_a_call_before_the_traps_or_after_main_is_reported_at_the_call(
        self,
    ):
        self.assertEqual(
            seen(Obs008, "trap_signals\n\n" + self.TRAPS + "\n" + self.MAIN),
            (True, [(1, 1)]),
        )
        self.assertEqual(
            seen(Obs008, self.TRAPS + "\n" + self.MAIN + "trap_signals\n"),
            (True, [(5, 1)]),
        )

    def test_an_argument_makes_it_another_command(self):
        self.assertEqual(
            seen(Obs008, self.TRAPS + "\ntrap_signals INT\n\n" + self.MAIN),
            (True, [(6, 1)]),
        )

    def test_the_two_functions_are_canonical_when_the_script_has_them(self):
        """Check the two functions are canonical when the script has.

        Check that the two functions are the canonical text when the
        script carries them.
        """
        ok = (
            BLOCKS["on_signal"].strip()
            + "\n"
            + BLOCKS["trap_signals"].strip()
            + "\n"
            + self.TRAPS
            + "trap_signals\n"
            + self.MAIN
        )
        self.assertEqual(seen(Obs008, ok), (True, []))
        changed = ok.replace("kill -l", "echo")
        self.assertEqual(seen(Obs008, changed), (True, [(1, 1)]))
        self.assertEqual(
            seen(Obs008, ok.replace('trap "on_signal ${name}"', "trap ':'")),
            (True, [(7, 1)]),
        )

    def test_the_trap_inside_trap_signals_is_not_one_of_the_scripts_traps(
        self,
    ):
        text = BLOCKS["trap_signals"].strip() + "\n" + self.TRAPS
        self.assertEqual(seen(Obs004, text)[1], [])
