# python-kind: test
"""Tests for PLT-001..005 (plt.py) and TIR-001..004 (tir.py)."""
import unittest

from bashcheck.config import Thresholds, TierLimits
from bashcheck.rules.plt import Plt001, Plt002, Plt003, Plt004, Plt005
from bashcheck.rules.tir import Tir001, Tir002, Tir003, Tir004
from tests.helpers import run_rule

MEDIUM = (
    "log",
    "die",
    "usage",
    "main",
    "on_error",
    "start_run_log",
    "cleanup",
)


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


class Plt001Rule(unittest.TestCase):
    def test_long_options(self):
        self.assertEqual(
            seen(Plt001, "sed --in-place s/a/b/ f\ngrep --perl-regexp x f\n"),
            (True, [(1, 5), (2, 6)]),
        )

    def test_date_in_a_bundle(self):
        self.assertEqual(seen(Plt001, "date -ud @0\n"), (True, [(1, 6)]))

    def test_sed_script_is_not_an_option(self):
        self.assertEqual(seen(Plt001, "sed -n -e 's/i/j/p' f\n"), (True, []))

    def test_names_as_text(self):
        self.assertEqual(seen(Plt001, "echo stat timeout\n"), (False, []))

    def test_base64_wrap(self):
        self.assertEqual(
            seen(Plt001, "base64 -w 0 f\nbase64 -D f\n"),
            (True, [(1, 8), (2, 8)]),
        )

    def test_xargs_is_left_to_pip_004(self):
        self.assertEqual(seen(Plt001, "xargs rm\n"), (True, []))


class Plt002Rule(unittest.TestCase):
    def test_detector_may_use_uname(self):
        text = (
            'detect_platform() {\n  case "$(uname -s)" in\n    '
            'Linux)\n      printf "%s\\n" linux\n      ;;\n  esac\n}\n'
        )
        self.assertEqual(seen(Plt002, text), (True, []))

    def test_testing_the_detector_directly(self):
        self.assertEqual(
            seen(
                Plt002,
                "detect_platform() {\n  echo linux\n}\nif [[ "
                '"$(detect_platform)" == linux ]]; then\n  :\nfi\n',
            ),
            (True, [(4, 4)]),
        )

    def test_no_detection_at_all(self):
        self.assertEqual(seen(Plt002, "echo a\n"), (False, []))

    def test_msystem(self):
        self.assertEqual(seen(Plt002, 'echo "${MSYSTEM}"\n'), (True, [(1, 7)]))


class Plt003Rule(unittest.TestCase):
    def test_absolute_path_behind_a_wrapper(self):
        self.assertEqual(
            seen(Plt003, "sudo /usr/bin/env x\n"), (True, [(1, 6)])
        )

    def test_a_path_that_is_an_argument_is_fine(self):
        self.assertEqual(seen(Plt003, "cp a /usr/local/bin/b\n"), (True, []))

    def test_sys_and_redirect(self):
        self.assertEqual(
            seen(Plt003, "read -r x < /sys/class/net\n"), (True, [(1, 13)])
        )

    def test_proc_prefix_only_at_the_start(self):
        self.assertEqual(seen(Plt003, "echo /processing\n"), (True, []))


class Plt004Rule(unittest.TestCase):
    def test_one_finding_per_command(self):
        self.assertEqual(
            seen(Plt004, "docker run -v /a:/a -v /b:/b img\n"),
            (True, [(1, 15)]),
        )

    def test_other_tools(self):
        self.assertEqual(seen(Plt004, "ls /tmp\n"), (False, []))

    def test_assignment_must_be_the_exact_value(self):
        self.assertEqual(
            seen(Plt004, "MSYS_NO_PATHCONV=0 az x /y\n"), (True, [(1, 25)])
        )


class Plt005Rule(unittest.TestCase):
    def test_after_double_dash_is_a_file_name(self):
        self.assertEqual(seen(Plt005, "ln -- -s b\n"), (True, []))
        self.assertEqual(seen(Plt005, "ln -s -- a b\n"), (True, [(1, 1)]))

    def test_through_sudo_command_and_in_a_function(self):
        self.assertEqual(
            seen(
                Plt005,
                "sudo ln -s a b\ncommand ln -s a b\nf() {\n  ln -sf a b\n}\n",
            ),
            (True, [(1, 1), (2, 1), (4, 3)]),
        )

    def test_other_commands_are_outside(self):
        self.assertEqual(
            seen(Plt005, "cp -s a b\n/bin/ln -s a b\n"), (False, [])
        )

    def test_long_option(self):
        self.assertEqual(seen(Plt005, "ln --symbolic a b\n"), (True, [(1, 1)]))

    def test_ln_as_text(self):
        self.assertEqual(seen(Plt005, "echo ln -s\n"), (False, []))


def functions_text(names):
    """Return a script that defines a function for each name.

    Args:
        names: The function names.

    Returns:
        The script text.
    """
    return "".join(f"{name}() {{\n  :\n}}\n" for name in names)


class TierRules(unittest.TestCase):
    def test_tir_001_threshold(self):
        text = "echo 1\necho 2\n"
        self.assertEqual(
            seen(
                Tir001, text, Thresholds(tiers=TierLimits(max_small_lines=1))
            ),
            (True, [(1, 1)]),
        )
        self.assertEqual(
            seen(
                Tir001, text, Thresholds(tiers=TierLimits(max_small_lines=2))
            ),
            (False, []),
        )

    def test_tir_001_large_needs_require_commands(self):
        text = functions_text(MEDIUM) + "echo 1\necho 2\n"
        self.assertEqual(
            seen(
                Tir001,
                text,
                Thresholds(
                    tiers=TierLimits(max_small_lines=1, max_medium_lines=1)
                ),
            ),
            (True, [(1, 1)]),
        )

    def test_tir_001_library_has_no_tier(self):
        self.assertEqual(
            seen(Tir001, "# script-kind: library\n" + "echo a\n" * 30),
            (False, []),
        )

    def test_tir_002_reports_the_first_trigger(self):
        self.assertEqual(
            seen(Tir002, "echo a\ntrap x EXIT\nt=$(mktemp)\n"),
            (True, [(2, 1)]),
        )

    def test_tir_002_no_trigger(self):
        self.assertEqual(seen(Tir002, "echo a\n"), (False, []))

    def test_tir_003_applies_to_small_scripts_only(self):
        self.assertEqual(seen(Tir003, "t=$(mktemp)\n"), (False, []))

    def test_tir_003_missing_log_is_stx_004s(self):
        self.assertEqual(
            seen(
                Tir003,
                'readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"\n',
            ),
            (True, []),
        )

    def test_tir_004_default_branch_must_do_something(self):
        text = (
            'main() {\n  case "${1:-}" in\n    -h | --help)\n      usage\n'
            "      ;;\n    -*)\n"
            '      die 2 "unknown option: ${1} (try --help)"\n      ;;\n'
            "    *)\n      ;;\n  esac\n}\n"
        )
        self.assertEqual(seen(Tir004, text), (True, [(9, 5)]))

    def test_tir_004_wrong_subject(self):
        self.assertEqual(
            seen(
                Tir004,
                'main() {\n  case "${1}" in\n    *)\n      :\n    '
                "  ;;\n  esac\n}\n",
            ),
            (True, [(1, 1)]),
        )

    def test_tir_004_main_written_as_a_subshell(self):
        self.assertEqual(seen(Tir004, "main() (\n  :\n)\n"), (True, [(1, 1)]))

    def test_tir_004_no_main(self):
        self.assertEqual(seen(Tir004, "echo a\n"), (False, []))
