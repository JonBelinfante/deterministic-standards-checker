# python-kind: test
"""Tests for CFG-001 to CFG-008 (bashcheck/rules/cfg.py)."""
import unittest

from bashcheck.rules.cfg import Cfg001, Cfg002, Cfg003
from bashcheck.rules.cfg_loading import Cfg007, Cfg008
from bashcheck.rules.cfg_numbers import Cfg006
from bashcheck.rules.cfg_paths import Cfg004, Cfg005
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


class Cfg001Rule(unittest.TestCase):
    def test_names_are_matched_in_any_case_and_inside_longer_names(self):
        self.assertEqual(
            seen(Cfg001, "MyPassWord=x\nclient_secret_key=y\n"),
            (True, [(1, 1), (2, 1)]),
        )

    def test_empty_is_not_a_secret(self):
        self.assertEqual(seen(Cfg001, 'token=""\ntoken=\n'), (True, []))

    def test_value_from_a_command_or_variable(self):
        self.assertEqual(
            seen(Cfg001, 'token="$(cat f)"\npassword="${1}"\n'), (True, [])
        )

    def test_other_names(self):
        self.assertEqual(seen(Cfg001, "name=bob\n"), (False, []))


class Cfg002Rule(unittest.TestCase):
    def test_reads_of_names_the_script_set_are_fine(self):
        self.assertEqual(
            seen(Cfg002, 'readonly A=1\nreadonly B="${A}/x"\n'), (True, [])
        )

    def test_command_substitution_reads_count(self):
        self.assertEqual(
            seen(Cfg002, 'x=$(echo "${USER}")\n'), (True, [(1, 11)])
        )

    def test_bash_provided_names(self):
        self.assertEqual(
            seen(Cfg002, 'x="${BASH_VERSINFO[0]}${PWD}"\n'), (True, [])
        )

    def test_loop_variable_is_set_by_the_loop(self):
        self.assertEqual(
            seen(Cfg002, 'for f in a b; do\n  echo "${f}"\ndone\n'), (True, [])
        )

    def test_function_bodies_are_not_this_rules_business(self):
        self.assertEqual(
            seen(Cfg002, 'f() {\n  echo "${HOME}"\n}\n'), (True, [])
        )

    def test_import_with_a_second_variable_default(self):
        self.assertEqual(
            seen(Cfg002, 'readonly D="${D:-${HOME}}"\n'), (True, [])
        )


class Cfg003Rule(unittest.TestCase):
    def test_a_host_name_needs_whole_labels_before_a_known_domain(self):
        for text, found in (
            ("ping u@db.example.COM:22/x\n", [(1, 6)]),
            ("ping .com a..com com example.comx\n", []),
        ):
            with self.subTest(text=text):
                self.assertEqual(seen(Cfg003, text), (True, found))

    def test_other_schemes(self):
        self.assertEqual(
            seen(Cfg003, "git clone ssh://git@example.org/r\n"),
            (True, [(1, 11)]),
        )

    def test_loopback_forms(self):
        self.assertEqual(
            seen(Cfg003, "curl http://127.0.0.1:9/ http://[::1]/ localhost\n"),
            (True, []),
        )

    def test_file_names_are_not_host_names(self):
        self.assertEqual(
            seen(Cfg003, "cp report.txt notes.md config.json\n"), (True, [])
        )

    def test_version_numbers_with_three_parts(self):
        self.assertEqual(seen(Cfg003, "echo 1.2.3\n"), (True, []))

    def test_comments_and_here_documents_are_not_arguments(self):
        self.assertEqual(
            seen(
                Cfg003,
                "cat <<'X'\nhttp://example.com\nX\n# http://example.com\n",
            ),
            (True, []),
        )

    def test_address_in_a_double_quoted_string(self):
        self.assertEqual(
            seen(Cfg003, 'echo "see http://example.com"\n'), (True, [(1, 6)])
        )

    def test_bad_octets_are_not_an_address(self):
        self.assertEqual(seen(Cfg003, "echo 999.1.1.1\n"), (True, []))


class Cfg004Rule(unittest.TestCase):
    def test_only_constants_are_checked(self):
        self.assertEqual(
            seen(Cfg004, "x=/etc/hosts\nf() {\n  local y=/usr/bin\n}\n"),
            (False, []),
        )

    def test_relative_and_computed_paths(self):
        self.assertEqual(
            seen(
                Cfg004,
                'readonly A=logs\nreadonly B="${A}/x"\nreadonly '
                'C="${C:-./x}"\n',
            ),
            (True, []),
        )

    def test_dev_paths(self):
        self.assertEqual(
            seen(Cfg004, "readonly A=/dev/stderr\nreadonly B=/dev/stdin\n"),
            (True, []),
        )

    def test_tmp_subdirectory_is_a_fixed_path(self):
        self.assertEqual(
            seen(Cfg004, "readonly A=/tmp/app\n"), (True, [(1, 10)])
        )

    def test_declare_r_and_typeset_r_make_constants(self):
        self.assertEqual(
            seen(
                Cfg004,
                "declare -r A=/etc\ntypeset -ri B=/var\ndeclare C=/etc\n",
            ),
            (True, [(1, 12), (2, 13)]),
        )

    def test_assigned_then_readonly(self):
        self.assertEqual(
            seen(Cfg004, "A=/etc\nreadonly A\n"), (True, [(1, 1)])
        )
        self.assertEqual(seen(Cfg004, "A=/etc\nA=x\nreadonly A\n"), (True, []))


class Cfg005Rule(unittest.TestCase):
    def test_locals_loop_variables_and_read_targets(self):
        text = (
            "f() {\n  local a=1\n  for i in x; do\n    read -r line\n "
            '   echo "${a}${i}${line}"\n  done\n}\n'
        )
        self.assertEqual(seen(Cfg005, text), (True, []))

    def test_variable_set_without_local_in_the_same_function(self):
        self.assertEqual(
            seen(Cfg005, 'f() {\n  x=1\n  echo "${x}"\n}\n'), (True, [])
        )

    def test_set_by_another_function_is_not_this_ones(self):
        self.assertEqual(
            seen(Cfg005, 'g() {\n  x=1\n}\nf() {\n  echo "${x}"\n}\n'),
            (True, [(5, 9)]),
        )

    def test_here_document_in_a_function(self):
        self.assertEqual(
            seen(Cfg005, "f() {\n  cat <<EOF\n${HOME}\nEOF\n}\n"),
            (True, [(3, 1)]),
        )

    def test_special_parameters(self):
        self.assertEqual(
            seen(
                Cfg005,
                'f() {\n  echo "${1}" "$@" "$#" "${FUNCNAME[0]}" '
                '"${LINENO}"\n}\n',
            ),
            (True, []),
        )

    def test_no_functions(self):
        self.assertEqual(seen(Cfg005, 'echo "${HOME}"\n'), (False, []))

    def test_an_expansion_is_reported_once(self):
        self.assertEqual(
            seen(Cfg005, 'f() {\n  echo "${HOME}"\n}\n'), (True, [(2, 9)])
        )


class Cfg006Rule(unittest.TestCase):
    def test_arithmetic_expansion_is_a_use(self):
        for use, col in (
            ("echo $(( n_max + 1 ))", 12),
            ("echo $(( ${n_max} + 1 ))", 12),
            ("total=$(( n_max * 2 ))", 13),
            ("(( n_max > 3 ))", 6),
        ):
            text = (
                'main() {\n  local n_max\n  case "${1}" in '
                '--n-max) n_max="${2}" ;; esac\n  ' + use + "\n}\n"
            )
            self.assertEqual(seen(Cfg006, text), (True, [(4, col)]), use)

    def test_arithmetic_on_other_names_and_copies_are_not_uses(self):
        for use in (
            "echo $(( other_n_max + 1 ))",
            "echo $(( n_max2 + 1 ))",
            'x="${n_max}"',
        ):
            self.assertEqual(
                seen(
                    Cfg006,
                    'main() {\n  local n_max\n  case "${1}" in '
                    '--n-max) n_max="${2}" ;; esac\n  ' + use + "\n}\n",
                ),
                (True, []),
                use,
            )

    def test_environment_value_never_used(self):
        self.assertEqual(
            seen(
                Cfg006,
                'readonly KEEP_DAYS="${KEEP_DAYS:-14}"\nmain() '
                '{\n  local k="${KEEP_DAYS}"\n}\n',
            ),
            (True, []),
        )

    def test_environment_value_used_without_a_check(self):
        text = (
            'readonly KEEP_DAYS="${KEEP_DAYS:-14}"\nmain() {\n  find '
            '. -mtime "+${KEEP_DAYS}"\n}\n'
        )
        self.assertEqual(seen(Cfg006, text), (True, [(3, 19)]))

    def test_environment_value_checked_in_check_environment(self):
        text = (
            'readonly KEEP_DAYS="${KEEP_DAYS:-14}"\ncheck_environment() {\n'
            '  require_integer KEEP_DAYS "${KEEP_DAYS}"\n}\n'
            'main() {\n  find . -mtime "+${KEEP_DAYS}"\n}\n'
        )
        self.assertEqual(seen(Cfg006, text), (True, []))

    def test_check_by_pattern(self):
        text = (
            'main() {\n  case "${1}" in\n    --max-count)\n'
            '      max_count="${2}"\n      ;;\n  esac\n'
            '  [[ "${max_count}" =~ ${INTEGER_PATTERN} ]] || die 2 x\n'
            '  seq "${max_count}"\n}\n'
        )
        self.assertEqual(seen(Cfg006, text), (True, []))

    def test_arithmetic_is_a_use(self):
        text = (
            'main() {\n  case "${1}" in\n    --max-size)\n      '
            'max_size="${2}"\n      ;;\n  esac\n  (( max_size > 0 '
            "))\n}\n"
        )
        self.assertEqual(seen(Cfg006, text), (True, [(7, 6)]))

    def test_other_names_are_not_tracked(self):
        self.assertEqual(
            seen(Cfg006, 'readonly NAME="${NAME:-x}"\n'), (False, [])
        )


class Cfg007Rule(unittest.TestCase):
    CHECKED = (
        'readonly A="${A:-}"\ncheck_environment() {\n'
        '  if [[ -z "${A}" ]]; then\n'
        "    die 2 'A must be set'\n"
        "  fi\n}\n"
        "main() {\n  check_environment\n}\n"
    )

    def test_checked_and_called(self):
        self.assertEqual(seen(Cfg007, self.CHECKED), (True, []))

    def test_wrong_message(self):
        text = self.CHECKED.replace("A must be set", "A is missing")
        self.assertEqual(seen(Cfg007, text), (True, [(1, 1)]))

    def test_defaults_are_not_required_values(self):
        self.assertEqual(seen(Cfg007, 'readonly A="${A:-1}"\n'), (False, []))

    def test_config_file_is_optional(self):
        self.assertEqual(
            seen(Cfg007, 'readonly CONFIG_FILE="${CONFIG_FILE:-}"\n'),
            (False, []),
        )

    def test_no_main(self):
        text = self.CHECKED.split("main()")[0]
        self.assertEqual(seen(Cfg007, text), (True, []))


class Cfg008Rule(unittest.TestCase):
    def test_declared_but_never_read(self):
        self.assertEqual(
            seen(Cfg008, 'readonly CONFIG_FILE="${CONFIG_FILE:-}"\necho a\n'),
            (True, [(2, 1)]),
        )

    def test_dot_command(self):
        self.assertEqual(
            seen(Cfg008, ". ./lib.sh\n"), (True, [(1, 1), (1, 1)])
        )

    def test_other_text_in_the_load_line(self):
        text = (
            'readonly CONFIG_FILE="${CONFIG_FILE:-}"\n[[ -n '
            '"${CONFIG_FILE}" ]] && source "${CONFIG_FILE}"\n'
        )
        self.assertEqual(seen(Cfg008, text), (True, [(2, 1)]))

    def test_nothing_to_check(self):
        self.assertEqual(seen(Cfg008, "echo a\n"), (False, []))
