# python-kind: test
"""Test where CLEANUP_PATHS may be changed (BSH-ERR-004, BSH-SEC-001).

Bash decision 029: an addition made in another shell is lost, and a path
that is unset or overwritten is never removed, so the file stays behind.
The golden samples give one case for each clause; these tests give the
variations of each.
"""
import unittest

from bashcheck.rules.registry import RULE_CLASSES
from tests.helpers import run_rule

BY_ID = {rule.rule_id: rule for rule in RULE_CLASSES}
ERR_004 = BY_ID["BSH-ERR-004"]
SEC_001 = BY_ID["BSH-SEC-001"]

MAKER = (
    "make_tmp() {\n"
    "  local tmp\n"
    "\n"
    '  tmp="$(mktemp)"\n'
    '  CLEANUP_PATHS+=("${tmp}")\n'
    "}\n"
)


def lines(rule, text):
    """Give the lines of a rule's findings.

    Args:
        rule: The rule class.
        text: The script.

    Returns:
        The lines.
    """
    return [found.line for found in run_rule(rule, text).findings]


class AnAdditionInAnotherShell(unittest.TestCase):
    def test_a_background_job_is_another_shell(self):
        text = MAKER + "\nf() {\n  make_tmp &\n}\n"
        self.assertEqual(lines(ERR_004, text), [9])

    def test_a_pipeline_with_a_group_is_another_shell(self):
        text = (
            "{\n"
            '  CLEANUP_PATHS+=("x")\n'
            "} | cat\n"
        )
        self.assertIn(2, lines(ERR_004, text))

    def test_a_function_that_calls_one_that_adds_adds_too(self):
        text = (
            MAKER
            + "\nouter() {\n  make_tmp\n}\n"
            + '\nf() {\n  local x\n\n  x="$(outer)"\n}\n'
        )
        self.assertEqual(lines(ERR_004, text), [15])

    def test_a_call_in_the_main_shell_is_accepted(self):
        text = MAKER + "\nouter() {\n  make_tmp\n}\n\nouter\n"
        self.assertEqual(lines(ERR_004, text), [])

    def test_an_unrelated_function_may_be_captured(self):
        text = 'name() {\n  printf x\n}\n\nf() {\n  x="$(name)"\n}\n'
        self.assertEqual(lines(ERR_004, text), [])

    def test_a_call_in_a_wrapper_is_judged_by_its_command(self):
        text = MAKER + "\nf() {\n  command make_tmp | cat\n}\n"
        self.assertEqual(lines(ERR_004, text), [9])


class AListThatStartsWithTheMktemp(unittest.TestCase):
    def test_or_die_then_the_append_is_accepted(self):
        text = 't="$(mktemp)" || exit 1\nCLEANUP_PATHS+=("${t}")\n'
        self.assertEqual(lines(ERR_004, text), [])

    def test_a_mktemp_after_the_operator_is_still_judged_on_its_own(self):
        text = 'true || t="$(mktemp)"\nCLEANUP_PATHS+=("${t}")\n'
        self.assertEqual(lines(ERR_004, text), [1])


class APathThatIsDroppedFromTheArray(unittest.TestCase):
    def test_unset_of_the_whole_array_is_reported(self):
        self.assertEqual(lines(ERR_004, "unset -v CLEANUP_PATHS\n"), [1])

    def test_unset_of_another_name_is_not(self):
        self.assertEqual(lines(ERR_004, "unset OTHER\n"), [])

    def test_assigning_one_element_is_reported(self):
        self.assertEqual(lines(ERR_004, 'CLEANUP_PATHS[0]="x"\n'), [1])

    def test_a_local_copy_of_the_array_is_reported(self):
        text = "f() {\n  local -a CLEANUP_PATHS=()\n}\n"
        self.assertEqual(lines(ERR_004, text), [2])

    def test_a_prefix_assignment_is_reported(self):
        self.assertEqual(lines(ERR_004, "CLEANUP_PATHS=x true\n"), [1])


class AMktempThatOnlyMakesUpAName(unittest.TestCase):
    def test_the_long_option_is_reported(self):
        text = 't="$(mktemp --dry-run "${b}.XXXXXX")"\n'
        self.assertEqual(lines(SEC_001, text), [1])

    def test_a_group_of_short_options_with_u_is_reported(self):
        text = 't="$(mktemp -ud "${b}.XXXXXX")"\n'
        self.assertEqual(lines(SEC_001, text), [1])

    def test_other_options_are_not(self):
        text = 't="$(mktemp -d --suffix=-u "${b}.XXXXXX")"\n'
        self.assertEqual(lines(SEC_001, text), [])

    def test_an_option_that_is_not_text_is_not(self):
        text = 't="$(mktemp "${opt}" "${b}.XXXXXX")"\n'
        self.assertEqual(lines(SEC_001, text), [])

    def test_both_faults_are_reported(self):
        self.assertEqual(lines(SEC_001, 't="$(mktemp -u)"\n'), [1, 1])
