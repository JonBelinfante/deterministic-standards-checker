"""Tests for FUN-001 to FUN-003 (bashcheck/rules/fun.py)."""
import unittest

from bashcheck.config import Thresholds
from bashcheck.rules.fun import Fun001, Fun002, Fun003
from tests.helpers import run_rule


def seen(rule, text, config=None):
    outcome = run_rule(rule, text, config)
    return outcome.applicable, [(f.line, f.column) for f in outcome.findings]


class Fun001Rule(unittest.TestCase):
    def test_star_is_not_at(self):
        self.assertEqual(seen(Fun001, 'f() {\n  echo "$*"\n}\n'), (True, [(2, 9)]))

    def test_functions_nested_in_a_function_are_their_own(self):
        text = 'f() {\n  g() {\n    echo "${1}"\n  }\n}\n'
        self.assertEqual(seen(Fun001, text), (True, [(3, 11)]))

    def test_arguments_inside_a_substitution(self):
        self.assertEqual(seen(Fun001, 'f() {\n  local x\n\n  x="$(echo "${1}")"\n}\n'), (True, [(4, 14)]))

    def test_zero_is_not_positional(self):
        self.assertEqual(seen(Fun001, 'f() {\n  echo "${0##*/}"\n}\n'), (True, []))

    def test_top_level_is_not_a_function(self):
        self.assertEqual(seen(Fun001, 'echo "${1}"\n'), (False, []))

    def test_main_may_use_arguments_anywhere(self):
        self.assertEqual(seen(Fun001, 'main() {\n  echo "${1}" "$#"\n  shift\n}\n'), (True, []))


class Fun002Rule(unittest.TestCase):
    def test_threshold(self):
        text = 'f() {\n  local a="${1}" b="${2}"\n}\n'
        self.assertEqual(seen(Fun002, text, Thresholds(max_function_params=1)), (True, [(1, 1)]))
        self.assertEqual(seen(Fun002, text, Thresholds(max_function_params=2)), (True, []))

    def test_highest_number_counts(self):
        self.assertEqual(seen(Fun002, 'f() {\n  local a="${9}"\n}\n'), (True, [(1, 1)]))


class Fun003Rule(unittest.TestCase):
    def test_requires_none(self):
        self.assertEqual(seen(Fun003, "# Requires: none\nf() {\n  :\n}\n"), (True, []))

    def test_keyword_style_definition(self):
        self.assertEqual(seen(Fun003, "function test {\n  :\n}\n"), (True, [(1, 1)]))

    def test_no_functions(self):
        self.assertEqual(seen(Fun003, "echo\n"), (False, []))


if __name__ == "__main__":
    unittest.main()
