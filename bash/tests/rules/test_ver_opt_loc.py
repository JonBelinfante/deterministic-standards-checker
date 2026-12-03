# python-kind: test
"""Tests for the VER, OPT and LOC rules.

VER-001/002 (ver.py), OPT-001 to OPT-004 (opt.py) and LOC-001 (loc.py).
"""
import unittest

from bashcheck.canonical import BLOCKS
from bashcheck.rules.loc import Loc001
from bashcheck.rules.opt import Opt001, Opt002, Opt003, Opt004
from bashcheck.rules.ver import Ver001, Ver002
from tests.helpers import run_rule

GUARD = BLOCKS["version-guard"].strip() + "\n"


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


class Ver001Rule(unittest.TestCase):
    def test_assigning_a_new_variable(self):
        self.assertEqual(seen(Ver001, "GLOBSORT=x\n"), (True, [(1, 1)]))

    def test_in_arithmetic_and_in_a_string(self):
        self.assertEqual(
            seen(Ver001, 'echo "t=${SRANDOM}"\n'), (True, [(1, 9)])
        )

    def test_a_longer_name_is_a_different_variable(self):
        self.assertEqual(seen(Ver001, "echo $SRANDOM_OLD\n"), (True, []))

    def test_old_transforms(self):
        self.assertEqual(
            seen(Ver001, 'echo "${x@E}" "${x@P}" "${x@A}" "${x@a}"\n'),
            (True, []),
        )

    def test_array_subscript_transform(self):
        self.assertEqual(seen(Ver001, 'echo "${a[0]@u}"\n'), (True, [(1, 7)]))

    def test_local_dash_i(self):
        self.assertEqual(
            seen(Ver001, "f() {\n  local -I x\n}\n"), (True, [(2, 9)])
        )

    def test_a_shopt_after_5_0_in_the_name_list(self):
        self.assertEqual(
            seen(Ver001, "shopt -s nullglob array_expand_once\n"),
            (True, [(1, 19)]),
        )

    def test_the_bash_5_0_additions_are_allowed(self):
        text = (
            'now="${EPOCHSECONDS}"\necho "${EPOCHREALTIME}" '
            '"${BASH_ARGV0}"\nwait -f\nshopt -s localvar_inherit '
            "assoc_expand_once\n"
        )
        self.assertEqual(seen(Ver001, text), (True, []))

    def test_comments_are_not_checked(self):
        self.assertEqual(seen(Ver001, "# uses SRANDOM\necho a\n"), (True, []))


class Ver002Rule(unittest.TestCase):
    def test_no_strict_mode_line(self):
        self.assertEqual(seen(Ver002, "echo a\n"), (False, []))

    def test_comments_between_set_and_guard_are_ignored(self):
        self.assertEqual(
            seen(Ver002, "set -Eeuo pipefail\n# note\n" + GUARD), (True, [])
        )

    def test_library(self):
        self.assertEqual(
            seen(Ver002, "# script-kind: library\nset -Eeuo pipefail\n"),
            (False, []),
        )


class Opt001Rule(unittest.TestCase):
    def test_no_set_at_all(self):
        self.assertEqual(seen(Opt001, "echo a\n"), (False, []))

    def test_text_is_not_a_command(self):
        self.assertEqual(seen(Opt001, "echo set -x\n"), (False, []))


class Opt002Rule(unittest.TestCase):
    def test_query_form(self):
        self.assertEqual(seen(Opt002, "shopt -q nullglob\n"), (True, [(1, 1)]))

    def test_bare_shopt(self):
        self.assertEqual(seen(Opt002, "shopt\n"), (True, [(1, 1)]))

    def test_both_names_in_one_command(self):
        self.assertEqual(
            seen(Opt002, "shopt -s inherit_errexit nullglob\n"), (True, [])
        )


class Opt003Rule(unittest.TestCase):
    def test_library_is_exempt(self):
        self.assertEqual(
            seen(Opt003, "# script-kind: library\necho a\n"), (False, [])
        )

    def test_no_guard_but_shopt_present(self):
        self.assertEqual(
            seen(Opt003, "shopt -s inherit_errexit\n"), (True, [])
        )

    def test_nullglob_line_instead(self):
        self.assertEqual(
            seen(Opt003, GUARD + "shopt -s nullglob\n"), (True, [(5, 1)])
        )


class Opt004Rule(unittest.TestCase):
    def test_through_a_wrapper_and_as_text(self):
        self.assertEqual(
            seen(Opt004, "command alias x=y\necho alias\n"), (True, [(1, 1)])
        )


class Loc001Rule(unittest.TestCase):
    def test_pin_after_the_last_of_two_shopt_lines(self):
        text = (
            "shopt -s inherit_errexit\nshopt -s nullglob\nexport "
            "LC_COLLATE=C\nuniq f\n"
        )
        self.assertEqual(seen(Loc001, text), (True, []))

    def test_pin_between_the_shopt_lines_is_not_straight_after(self):
        text = (
            "shopt -s inherit_errexit\nexport LC_COLLATE=C\nshopt -s "
            "nullglob\nuniq f\n"
        )
        self.assertEqual(seen(Loc001, text), (True, [(4, 1)]))

    def test_command_used_only_as_an_argument(self):
        self.assertEqual(
            seen(
                Loc001, "find . -exec grep x {} +\nshopt -s inherit_errexit\n"
            ),
            (False, []),
        )

    def test_library(self):
        self.assertEqual(
            seen(Loc001, "# script-kind: library\nsort f\n"), (False, [])
        )
