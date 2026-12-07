# python-kind: test
"""Tests for FUN-001 to FUN-004 (bashcheck/rules/fun.py)."""
import unittest

from bashcheck.config import ConstructLimits, Thresholds
from bashcheck.rules.fun import Fun001, Fun002, Fun003, Fun004
from bashcheck.sources import SourceFile
from tests.helpers import run_rule


def seen(rule, text, config=None):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.
        config: The thresholds, or None for the defaults.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = run_rule(rule, text, config)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Fun001Rule(unittest.TestCase):
    def test_star_is_not_at(self):
        self.assertEqual(
            seen(Fun001, 'f() {\n  echo "$*"\n}\n'), (True, [(2, 9)])
        )

    def test_functions_nested_in_a_function_are_their_own(self):
        text = 'f() {\n  g() {\n    echo "${1}"\n  }\n}\n'
        self.assertEqual(seen(Fun001, text), (True, [(3, 11)]))

    def test_arguments_inside_a_substitution(self):
        self.assertEqual(
            seen(Fun001, 'f() {\n  local x\n\n  x="$(echo "${1}")"\n}\n'),
            (True, [(4, 14)]),
        )

    def test_zero_is_not_positional(self):
        self.assertEqual(
            seen(Fun001, 'f() {\n  echo "${0##*/}"\n}\n'), (True, [])
        )

    def test_top_level_is_not_a_function(self):
        self.assertEqual(seen(Fun001, 'echo "${1}"\n'), (False, []))

    def test_main_may_use_arguments_anywhere(self):
        self.assertEqual(
            seen(Fun001, 'main() {\n  echo "${1}" "$#"\n  shift\n}\n'),
            (True, []),
        )


class Fun002Rule(unittest.TestCase):
    def test_threshold(self):
        text = 'f() {\n  local a="${1}" b="${2}"\n}\n'
        self.assertEqual(
            seen(
                Fun002,
                text,
                Thresholds(constructs=ConstructLimits(max_function_params=1)),
            ),
            (True, [(1, 1)]),
        )
        self.assertEqual(
            seen(
                Fun002,
                text,
                Thresholds(constructs=ConstructLimits(max_function_params=2)),
            ),
            (True, []),
        )

    def test_highest_number_counts(self):
        self.assertEqual(
            seen(Fun002, 'f() {\n  local a="${9}"\n}\n'), (True, [(1, 1)])
        )


class Fun003Rule(unittest.TestCase):
    def test_requires_none(self):
        self.assertEqual(
            seen(Fun003, "# Requires: none\nf() {\n  :\n}\n"), (True, [])
        )

    def test_keyword_style_definition(self):
        self.assertEqual(
            seen(Fun003, "function test {\n  :\n}\n"), (True, [(1, 1)])
        )

    def test_no_functions(self):
        self.assertEqual(seen(Fun003, "echo\n"), (False, []))


def reader(*lines, name="check_cache"):
    """Return a script with one function that has these lines.

    Args:
        *lines: The lines of the function body.
        name: The function name.

    Returns:
        The script text.
    """
    return f"{name}() {{\n" + "".join(f"  {line}\n" for line in lines) + "}\n"


class Fun004Rule(unittest.TestCase):
    def test_a_read_verb_function_that_deletes(self):
        self.assertEqual(seen(Fun004, reader("rm -rf x")), (True, [(2, 3)]))

    def test_every_deleting_command(self):
        for command in (
            "rm x",
            "rmdir x",
            "unlink x",
            "shred x",
            "truncate -s 0 x",
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    seen(Fun004, reader(command)), (True, [(2, 3)])
                )

    def test_find_deletes_with_delete_or_exec_rm(self):
        self.assertEqual(
            seen(Fun004, reader("find . -delete")), (True, [(2, 3)])
        )
        self.assertEqual(
            seen(Fun004, reader("find . -exec rm {} +")), (True, [(2, 3)])
        )
        self.assertEqual(
            seen(Fun004, reader("find . -execdir rm {} +")), (True, [(2, 3)])
        )
        self.assertEqual(
            seen(Fun004, reader("find . -ok rm {} ';'")), (True, [(2, 3)])
        )

    def test_find_that_only_reads_is_accepted(self):
        self.assertEqual(
            seen(Fun004, reader("find . -name '*.log' -print")), (True, [])
        )
        self.assertEqual(
            seen(Fun004, reader("find . -exec wc -l {} +")), (True, [])
        )
        self.assertEqual(
            seen(Fun004, reader("find . -exec grep -l x {} +")), (True, [])
        )

    def test_stopping_a_process(self):
        for command in (
            'kill "${pid}"',
            "kill -9 1",
            "kill -TERM 1",
            "pkill x",
            "killall x",
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    seen(Fun004, reader(command)), (True, [(2, 3)])
                )

    def test_testing_a_process_or_listing_signals_is_not_stopping_it(self):
        self.assertEqual(seen(Fun004, reader('kill -0 "${pid}"')), (True, []))
        self.assertEqual(seen(Fun004, reader("kill -l")), (True, []))
        self.assertEqual(seen(Fun004, reader("pkill -0 worker")), (True, []))

    def test_code_the_checker_cannot_see(self):
        for command in (
            'eval "${x}"',
            'source "${x}"',
            '. "${x}"',
            '"${cmd[@]}"',
            "${tool} --version",
            '"$1" run',
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    seen(Fun004, reader(command)), (True, [(2, 3)])
                )

    def test_a_command_in_a_substitution_counts(self):
        self.assertEqual(
            seen(Fun004, reader("local out", 'out="$(rm x)"')),
            (True, [(3, 10)]),
        )

    def test_wrappers_are_looked_through(self):
        self.assertEqual(seen(Fun004, reader("sudo rm x")), (True, [(2, 3)]))
        self.assertEqual(
            seen(Fun004, reader("env A=1 rm x")), (True, [(2, 3)])
        )

    def test_command_v_is_a_lookup(self):
        self.assertEqual(seen(Fun004, reader("command -v rm")), (True, []))

    def test_other_verbs_may_do_anything(self):
        self.assertEqual(
            seen(Fun004, reader("rm x", name="remove_cache")), (False, [])
        )
        self.assertEqual(
            seen(Fun004, reader("rm x", name="cleanup")), (False, [])
        )

    def test_every_read_verb_counts_and_lookalikes_do_not(self):
        for verb in (
            "check",
            "count",
            "find",
            "get",
            "has",
            "is",
            "list",
            "print",
            "read",
            "report",
            "show",
            "validate",
            "verify",
        ):
            with self.subTest(verb=verb):
                self.assertEqual(
                    seen(Fun004, reader("rm x", name=f"{verb}_item")),
                    (True, [(2, 3)]),
                )
                self.assertEqual(
                    seen(Fun004, reader("rm x", name=verb)), (True, [(2, 3)])
                )
        for name in (
            "checkout_files",
            "getter_cache",
            "listing_logs",
            "isolate_files",
            "reporter_run",
            "readme_update",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    seen(Fun004, reader("rm x", name=name)), (False, [])
                )

    def test_the_verb_of_a_library_function_is_in_its_last_part(self):
        self.assertEqual(
            seen(Fun004, reader("rm x", name="files::get_total")),
            (True, [(2, 3)]),
        )
        self.assertEqual(
            seen(Fun004, reader("rm x", name="get::remove_files")), (False, [])
        )


class Fun004Calls(unittest.TestCase):
    def test_a_call_to_a_deleting_function_is_reported_at_the_call(self):
        text = "check_x() {\n  purge\n}\npurge() {\n  rm x\n}\n"
        self.assertEqual(seen(Fun004, text), (True, [(2, 3)]))

    def test_calls_are_followed_at_any_depth(self):
        text = (
            "check_x() {\n  a_step\n}\na_step() {\n  "
            "b_step\n}\nb_step() {\n  rm x\n}\n"
        )
        self.assertEqual(seen(Fun004, text), (True, [(2, 3)]))

    def test_calls_that_go_round_in_a_circle_end(self):
        text = (
            "check_x() {\n  a_step\n}\na_step() {\n  "
            "b_step\n}\nb_step() {\n  a_step\n  rm x\n}\n"
        )
        self.assertEqual(seen(Fun004, text), (True, [(2, 3)]))

    def test_a_function_that_calls_itself_does_not_loop(self):
        self.assertEqual(
            seen(Fun004, "check_x() {\n  check_x\n}\n"), (True, [])
        )

    def test_a_called_read_verb_function_is_judged_on_its_own(self):
        text = "check_a() {\n  get_b\n}\nget_b() {\n  rm x\n}\n"
        self.assertEqual(seen(Fun004, text), (True, [(5, 3)]))

    def test_a_read_helper_between_is_not_followed(self):
        text = (
            "check_a() {\n  step\n}\nstep() {\n  get_b\n}\nget_b() "
            "{\n  rm x\n}\n"
        )
        self.assertEqual(seen(Fun004, text), (True, [(8, 3)]))

    def test_a_call_to_a_harmless_function_is_fine(self):
        text = "check_a() {\n  step\n}\nstep() {\n  wc -l x\n}\n"
        self.assertEqual(seen(Fun004, text), (True, []))

    def test_log_and_die_are_not_effects(self):
        text = "check_a() {\n  log INFO x\n  die 1 y\n}\n"
        self.assertEqual(seen(Fun004, text), (True, []))

    def test_one_finding_for_each_command(self):
        self.assertEqual(
            seen(Fun004, reader("rm a", "kill 1", "eval x")),
            (True, [(2, 3), (3, 3), (4, 3)]),
        )

    def test_no_read_verb_function_means_not_applicable(self):
        self.assertEqual(seen(Fun004, "echo a\n"), (False, []))
        self.assertEqual(
            seen(Fun004, reader(":", name="build_it")), (False, [])
        )

    def test_the_message_says_what_and_why(self):
        outcome = Fun004().check(
            SourceFile("t.sh", reader("rm x").encode()), Thresholds()
        )
        self.assertEqual(
            outcome.findings[0].detail,
            "`check_cache` starts with the read verb `check` but "
            "deletes: `rm`",
        )
