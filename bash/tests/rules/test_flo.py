# python-kind: test
"""Tests for FLO-001 to FLO-010 (bashcheck/rules/flo.py)."""
import unittest

from bashcheck.config import ConstructLimits, Thresholds
from bashcheck.rules.flo import Flo001, Flo002, Flo003, Flo004, Flo005
from bashcheck.rules.flo_loops import Flo006, Flo007, Flo008, Flo009, Flo010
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


class Flo001Rule(unittest.TestCase):
    CHAIN = "if a; then\n  x\nelif b; then\n  y\nelse\n  z\nfi\n"

    def test_limit_is_a_threshold(self):
        self.assertEqual(
            seen(
                Flo001,
                self.CHAIN,
                Thresholds(constructs=ConstructLimits(max_elif_branches=0)),
            ),
            (True, [(3, 1)]),
        )
        self.assertEqual(
            seen(
                Flo001,
                self.CHAIN,
                Thresholds(constructs=ConstructLimits(max_elif_branches=1)),
            ),
            (True, []),
        )

    def test_no_if(self):
        self.assertEqual(seen(Flo001, "echo\n"), (False, []))


class Flo002Rule(unittest.TestCase):
    def test_pattern_comparison_is_not_a_literal(self):
        text = (
            'if [[ "${a}" == x* ]]; then\n  p\nelif [[ "${a}" == y '
            "]]; then\n  q\nfi\n"
        )
        self.assertEqual(seen(Flo002, text), (True, []))

    def test_regex_branch(self):
        text = (
            'if [[ "${a}" == x ]]; then\n  p\nelif [[ "${a}" =~ y ]]; '
            "then\n  q\nfi\n"
        )
        self.assertEqual(seen(Flo002, text), (True, []))

    def test_unquoted_variable_and_single_bracket_equals(self):
        text = (
            "if [[ $a = x ]]; then\n  p\nelif [[ ${a} == y ]]; then\n  q\nfi\n"
        )
        self.assertEqual(seen(Flo002, text), (True, [(1, 1)]))

    def test_branch_with_two_statements_in_the_condition(self):
        text = (
            'if x; [[ "${a}" == x ]]; then\n  p\nelif [[ "${a}" == y '
            "]]; then\n  q\nfi\n"
        )
        self.assertEqual(seen(Flo002, text), (True, []))

    def test_nested_if_is_judged_on_its_own(self):
        text = (
            'if x; then\n  if [[ "${a}" == p ]]; then\n    :\n  elif '
            '[[ "${a}" == q ]]; then\n    :\n  fi\nfi\n'
        )
        self.assertEqual(seen(Flo002, text), (True, [(2, 3)]))


class Flo003Rule(unittest.TestCase):
    def test_nested(self):
        text = (
            "if a; then\n  if b; then\n    x\n  elif c; then\n    y\n "
            " fi\nfi\n"
        )
        self.assertEqual(seen(Flo003, text), (True, [(2, 3)]))


class Flo004Rule(unittest.TestCase):
    def test_star_among_other_patterns_counts_only_alone(self):
        self.assertEqual(
            seen(Flo004, 'case "${x}" in\n  a | *)\n    p\n    ;;\nesac\n'),
            (True, []),
        )

    def test_star_prefix_is_not_the_default(self):
        self.assertEqual(
            seen(Flo004, 'case "${x}" in\n  a*)\n    p\n    ;;\nesac\n'),
            (True, [(1, 1)]),
        )


class Flo005Rule(unittest.TestCase):
    def test_function_body_group_and_while(self):
        self.assertEqual(
            seen(Flo005, "f() {\n  :\n}\n{ :; }\nwhile a; do :; done\n"),
            (True, [(2, 3), (4, 3), (5, 13)]),
        )

    def test_colon_among_other_commands_is_fine(self):
        self.assertEqual(
            seen(Flo005, "if a; then\n  :\n  b\nfi\n"), (True, [])
        )

    def test_true_is_not_covered(self):
        self.assertEqual(seen(Flo005, "if a; then\n  true\nfi\n"), (True, []))


class Flo006Rule(unittest.TestCase):
    def test_arithmetic_and_braces(self):
        self.assertEqual(
            seen(Flo006, 'cmd\n(( $? > 0 ))\necho "${?}"\n'),
            (True, [(2, 4), (3, 7)]),
        )

    def test_no_use(self):
        self.assertEqual(seen(Flo006, "cmd\n"), (False, []))

    def test_handler_named_inside_a_trap_string(self):
        text = """h() {\n  local s="${?}"\n}\ntrap 'h "${LINENO}"' ERR\n"""
        self.assertEqual(
            seen(Flo006, text), (False, [])
        )  # the only use is the handler's first line, which is allowed


class Flo007Rule(unittest.TestCase):
    def test_other_read_options_are_not_the_standard_form(self):
        self.assertEqual(
            seen(Flo007, "while IFS= read -r -d '' x; do\n  :\ndone\n"),
            (True, [(1, 7)]),
        )

    def test_read_outside_a_loop_condition_is_not_checked(self):
        self.assertEqual(seen(Flo007, "read -r a b\n"), (False, []))

    def test_double_quoted_empty_ifs(self):
        self.assertEqual(
            seen(Flo007, 'while IFS="" read -r x; do\n  :\ndone\n'), (True, [])
        )


class Flo008Rule(unittest.TestCase):
    def test_exit_inside_nested_loop_ends_the_script(self):
        self.assertEqual(
            seen(
                Flo008,
                "while true; do\n  for x in a; do\n    exit 1\n  done\ndone\n",
            ),
            (True, []),
        )

    def test_break_in_a_case_in_the_loop(self):
        self.assertEqual(
            seen(
                Flo008,
                "while :; do\n  case x in\n    *)\n      break\n  "
                "    ;;\n  esac\ndone\n",
            ),
            (True, []),
        )

    def test_until_with_a_real_condition(self):
        self.assertEqual(seen(Flo008, "until a; do\n  b\ndone\n"), (False, []))


class Flo009Rule(unittest.TestCase):
    def test_a_function_named_break_text(self):
        self.assertEqual(seen(Flo009, "echo break 2\n"), (False, []))


class Flo010Rule(unittest.TestCase):
    def test_unset_after_set_cancels_it(self):
        text = (
            "shopt -s nullglob\nshopt -u nullglob\nfor f in *; do\n  :\ndone\n"
        )
        self.assertEqual(seen(Flo010, text), (True, [(3, 10)]))
        self.assertEqual(
            seen(
                Flo010,
                "shopt -s nullglob\nshopt -u nullglob\nshopt -s "
                "nullglob\nfor f in *; do\n  :\ndone\n",
            ),
            (True, []),
        )

    def test_options_in_one_command_follow_their_flag(self):
        self.assertEqual(
            seen(
                Flo010,
                "shopt -s nullglob -u extglob\nfor f in *; do\n  :\ndone\n",
            ),
            (True, []),
        )
        self.assertEqual(
            seen(
                Flo010,
                "shopt -s extglob -u nullglob\nfor f in *; do\n  :\ndone\n",
            ),
            (True, [(2, 10)]),
        )

    def test_set_o_does_not_count(self):
        self.assertEqual(
            seen(Flo010, "set -o nullglob\nfor f in *; do\n  :\ndone\n"),
            (True, [(2, 10)]),
        )

    def test_question_mark_and_bracket_globs(self):
        self.assertEqual(
            seen(Flo010, "for f in a?.txt [ab].txt; do\n  :\ndone\n"),
            (True, [(1, 10), (1, 17)]),
        )

    def test_quoted_glob_is_text(self):
        self.assertEqual(
            seen(Flo010, "for f in '*.log'; do\n  :\ndone\n"), (False, [])
        )

    def test_nullglob_in_a_different_spelling_of_the_option_list(self):
        self.assertEqual(
            seen(
                Flo010,
                "shopt -s nullglob extglob\nfor f in *; do\n  :\ndone\n",
            ),
            (True, []),
        )

    def test_unset_does_not_count(self):
        self.assertEqual(
            seen(Flo010, "shopt -u nullglob\nfor f in *; do\n  :\ndone\n"),
            (True, [(2, 10)]),
        )
