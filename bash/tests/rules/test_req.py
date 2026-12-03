# python-kind: test
"""Tests for REQ-001 to REQ-004 (bashcheck/rules/req.py)."""
import unittest

from bashcheck.rules.req import Req001, Req002, Req003, Req004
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


class Req001Rule(unittest.TestCase):
    def test_repeated_name(self):
        self.assertEqual(
            seen(Req001, "# Requires: awk awk\n"), (True, [(1, 1)])
        )

    def test_none_with_others(self):
        self.assertEqual(
            seen(Req001, "# Requires: none awk\n"), (True, [(1, 1)])
        )

    def test_names_with_digits_and_dots(self):
        self.assertEqual(
            seen(Req001, "# Requires: md5sum python3 sha256sum\n"), (True, [])
        )


class Req002Rule(unittest.TestCase):
    def test_without_a_requires_line_the_rule_waits_for_req_001(self):
        self.assertEqual(seen(Req002, "awk 1 f\n"), (False, []))

    def test_each_command_is_reported_once(self):
        self.assertEqual(
            seen(Req002, "# Requires: none\nawk 1 f\nawk 2 f\nsed x\n"),
            (True, [(2, 1), (4, 1)]),
        )

    def test_substitution_and_condition(self):
        self.assertEqual(
            seen(
                Req002,
                '# Requires: none\nif grep -q x f; then\n  y="$(date)"\nfi\n',
            ),
            (True, [(2, 4), (3, 8)]),
        )

    def test_trap_text_is_not_a_command_run_here(self):
        self.assertEqual(
            seen(Req002, "# Requires: none\ntrap 'rm -f x' EXIT\n"), (True, [])
        )


class Req003Rule(unittest.TestCase):
    def test_xargs_name_counts_as_used(self):
        self.assertEqual(
            seen(Req003, "# Requires: rm xargs\nxargs rm\n"), (True, [])
        )

    def test_none_is_never_unused(self):
        self.assertEqual(
            seen(Req003, "# Requires: none\necho a\n"), (True, [])
        )

    def test_no_requires_line(self):
        self.assertEqual(seen(Req003, "echo a\n"), (False, []))


class Req004Rule(unittest.TestCase):
    LOOP = "  while (( $# > 0 )); do\n    shift\n  done\n"

    def main_with(self, requires, body):
        return "# Requires: " + requires + "\nmain() {\n" + body + "}\n"

    def test_none_list_needs_no_arguments(self):
        self.assertEqual(
            seen(
                Req004,
                self.main_with("none", self.LOOP + "  require_commands\n"),
            ),
            (True, []),
        )

    def test_no_main(self):
        self.assertEqual(
            seen(Req004, "# Requires: awk\necho a\n"), (False, [])
        )

    def test_quoted_names_are_the_same(self):
        self.assertEqual(
            seen(
                Req004,
                self.main_with(
                    "awk", self.LOOP + "  require_commands 'awk'\n"
                ),
            ),
            (True, []),
        )

    def test_after_the_loop_the_argument_check_and_check_environment(self):
        body = (
            self.LOOP + "  (( $# == 0 )) || die 2 'x'\n  check_environment\n  "
            "require_commands awk\n  work\n"
        )
        self.assertEqual(seen(Req004, self.main_with("awk", body)), (True, []))

    def test_before_the_loop_is_reported_at_the_call(self):
        body = "  require_commands awk\n" + self.LOOP
        self.assertEqual(
            seen(Req004, self.main_with("awk", body)), (True, [(3, 3)])
        )

    def test_another_statement_in_between_is_reported(self):
        body = self.LOOP + "  work\n  require_commands awk\n"
        self.assertEqual(
            seen(Req004, self.main_with("awk", body)), (True, [(6, 3)])
        )

    def test_no_loop_is_reported(self):
        self.assertEqual(
            seen(Req004, self.main_with("awk", "  require_commands awk\n")),
            (True, [(3, 3)]),
        )

    def test_a_different_list_is_reported(self):
        self.assertEqual(
            seen(
                Req004,
                self.main_with(
                    "awk sed", self.LOOP + "  require_commands awk\n"
                ),
            ),
            (True, [(6, 3)]),
        )
