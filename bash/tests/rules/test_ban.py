# python-kind: test
"""Tests for BAN-001 to BAN-013 (bashcheck/rules/ban.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""
import unittest

from bashcheck.rules.ban import (
    Ban001,
    Ban002,
    Ban003,
    Ban004,
    Ban005,
    Ban006,
    Ban007,
)
from bashcheck.rules.ban_input import (
    Ban008,
    Ban009,
    Ban010,
    Ban011,
    Ban012,
    Ban013,
)
from tests.helpers import run_rule


class Ban001Rule(unittest.TestCase):
    """BSH-BAN-001: No `eval`."""

    def test_eval(self):
        outcome = run_rule(Ban001, 'eval "$x"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban001, "sudo eval x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_through_env(self):
        outcome = run_rule(Ban001, "env A=1 eval x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_as_text(self):
        outcome = run_rule(Ban001, "echo eval\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_quoted_command_word(self):
        outcome = run_rule(Ban001, '"eval" x\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_no_statements(self):
        outcome = run_rule(Ban001, "# c\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (False, []),
        )


class Ban002Rule(unittest.TestCase):
    """BSH-BAN-002: No backtick command substitution."""

    def test_backticks(self):
        outcome = run_rule(Ban002, "echo `date`\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 6)]),
        )

    def test_in_a_string(self):
        outcome = run_rule(Ban002, 'echo "`date`"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 7)]),
        )

    def test_in_a_here_document(self):
        outcome = run_rule(Ban002, "cat <<EOF\n`date`\nEOF\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 1)]),
        )

    def test_in_arithmetic(self):
        outcome = run_rule(Ban002, "echo $(( `date` ))\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_none(self):
        outcome = run_rule(Ban002, "echo $(date)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban003Rule(unittest.TestCase):
    """BSH-BAN-003: No `[ ]` or `test`."""

    def test_(self):
        outcome = run_rule(Ban003, "[ -n x ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_test(self):
        outcome = run_rule(Ban003, "test -n x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_is_fine(self):
        outcome = run_rule(Ban003, "[[ -n x ]]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban003, "sudo [ x ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_as_an_argument(self):
        outcome = run_rule(Ban003, "echo [ x ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban004Rule(unittest.TestCase):
    """BSH-BAN-004: No `function` keyword."""

    def test_function_keyword(self):
        outcome = run_rule(Ban004, "function f { :; }\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_with_parentheses(self):
        outcome = run_rule(Ban004, "function g() { :; }\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_plain(self):
        outcome = run_rule(Ban004, "h() { :; }\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban005Rule(unittest.TestCase):
    """BSH-BAN-005: Use `source`, not `.`."""

    def test_dot(self):
        outcome = run_rule(Ban005, ". x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_unquoted_path(self):
        outcome = run_rule(Ban005, "source x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_quoted_path(self):
        outcome = run_rule(Ban005, 'source "x"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_single_quoted_path(self):
        outcome = run_rule(Ban005, "source 'x'\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_path_with_an_expansion_outside_the_quotes(self):
        outcome = run_rule(Ban005, 'source "$d"/x\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_quoted_expansion(self):
        outcome = run_rule(Ban005, 'source "${d}/x"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_no_path(self):
        outcome = run_rule(Ban005, "source\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban005, "sudo source x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban006Rule(unittest.TestCase):
    """BSH-BAN-006: No `expr`, `let` or `$[ ]`."""

    def test_old_arithmetic(self):
        outcome = run_rule(Ban006, "x=$[ 1 + 2 ]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 3)]),
        )

    def test_let(self):
        outcome = run_rule(Ban006, "let n=1\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_expr(self):
        outcome = run_rule(Ban006, "expr 1 + 2\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_expr_in_a_substitution(self):
        outcome = run_rule(Ban006, "x=$(expr 1 + 1)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 5)]),
        )

    def test_through_sudo_is_not_expr(self):
        outcome = run_rule(Ban006, "sudo expr 1\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_fine(self):
        outcome = run_rule(Ban006, "echo $(( 1 + 2 ))\n(( n = 1 ))\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban007Rule(unittest.TestCase):
    """Tests for BSH-BAN-007.

    No loops over command output split by the shell (`for f in $(ls)`).
    """

    def test_loop_over_ls(self):
        outcome = run_rule(Ban007, "for f in $(ls); do :; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_quoted(self):
        outcome = run_rule(Ban007, 'for f in "$(ls)"; do :; done\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_backticks(self):
        outcome = run_rule(Ban007, "for f in `ls`; do :; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_select(self):
        outcome = run_rule(Ban007, "select f in $(ls); do break; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 13)]),
        )

    def test_in_a_longer_list(self):
        outcome = run_rule(Ban007, "for f in a $(b) c; do :; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 12)]),
        )

    def test_fine(self):
        outcome = run_rule(Ban007, 'for f in "$@"; do :; done\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban008Rule(unittest.TestCase):
    """BSH-BAN-008: `read` always has `-r`."""

    def test_no_r(self):
        outcome = run_rule(Ban008, "read x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_with_r(self):
        outcome = run_rule(Ban008, "read -r x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_bundle(self):
        outcome = run_rule(Ban008, "read -rp 'p' x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_option_value_first(self):
        outcome = run_rule(Ban008, "read -p 'p' x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_option_value_then_r(self):
        outcome = run_rule(Ban008, "read -p 'p' -r x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_ifs_prefix(self):
        outcome = run_rule(Ban008, "IFS= read x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban008, "sudo read x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_t_takes_a_value(self):
        outcome = run_rule(Ban008, "read -t 5 x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_no_arguments(self):
        outcome = run_rule(Ban008, "read\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )


class Ban009Rule(unittest.TestCase):
    """BSH-BAN-009: No piping into a shell interpreter (`curl ."""

    def test_curl_to_bash(self):
        outcome = run_rule(Ban009, "curl x | bash\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban009, "curl x | sudo bash\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 10)]),
        )

    def test_middle_stage(self):
        outcome = run_rule(Ban009, "a | bash | b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 5)]),
        )

    def test_(self):
        outcome = run_rule(Ban009, "a |& bash\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 6)]),
        )

    def test_not_a_shell(self):
        outcome = run_rule(Ban009, "a | cat\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_shell_as_first_stage(self):
        outcome = run_rule(Ban009, "bash | a\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_redirect_is_not_a_pipe(self):
        outcome = run_rule(Ban009, "bash < x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban010Rule(unittest.TestCase):
    """Tests for BSH-BAN-010.

    No indirect expansion (`${!name}`) and no namerefs (`declare -n`,
    `local -n`).
    """

    def test_indirect(self):
        outcome = run_rule(Ban010, 'echo "${!x}"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 7)]),
        )

    def test_indices(self):
        outcome = run_rule(Ban010, 'echo "${!arr[@]}"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_prefix_names(self):
        outcome = run_rule(Ban010, 'echo "${!prefix*}"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_with_a_default(self):
        outcome = run_rule(Ban010, 'echo "${!x:-d}"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 7)]),
        )

    def test_declare_n(self):
        outcome = run_rule(Ban010, "declare -n r=x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_local_n(self):
        outcome = run_rule(Ban010, "local -n r\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_combined(self):
        outcome = run_rule(Ban010, "declare -rn r\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_declare_a(self):
        outcome = run_rule(Ban010, "declare -a x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_length(self):
        outcome = run_rule(Ban010, 'echo "${#x}"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )


class Ban011Rule(unittest.TestCase):
    """BSH-BAN-011: Use `command -v`, not `which`."""

    def test_which(self):
        outcome = run_rule(Ban011, "which ls\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_command_v(self):
        outcome = run_rule(Ban011, "command -v ls\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_through_command(self):
        outcome = run_rule(Ban011, "command which ls\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_in_a_substitution(self):
        outcome = run_rule(Ban011, "x=$(which y)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 5)]),
        )


class Ban012Rule(unittest.TestCase):
    """BSH-BAN-012: `echo` takes no options and only literal text."""

    def test_no_arguments(self):
        outcome = run_rule(Ban012, "echo\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_text(self):
        outcome = run_rule(Ban012, "echo hi\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_option(self):
        outcome = run_rule(Ban012, "echo -n hi\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_expansion(self):
        outcome = run_rule(Ban012, 'echo "$x"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_quoted_text(self):
        outcome = run_rule(Ban012, 'echo "a"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban012, "sudo echo x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_substitution(self):
        outcome = run_rule(Ban012, "echo $(cmd)\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )


class Ban013Rule(unittest.TestCase):
    """BSH-BAN-013: No `sh -c` or `bash -c` with a command string."""

    def test_c(self):
        outcome = run_rule(Ban013, "bash -c 'x'\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_sh_c(self):
        outcome = run_rule(Ban013, "sh -c x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_bundle(self):
        outcome = run_rule(Ban013, "bash -lc x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_script(self):
        outcome = run_rule(Ban013, "bash script.sh\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, []),
        )

    def test_through_sudo(self):
        outcome = run_rule(Ban013, "sudo bash -c x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_norc(self):
        outcome = run_rule(Ban013, "bash --norc -c x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 1)]),
        )

    def test_option_after_the_script_belongs_to_the_script(self):
        for text in (
            'bash ./tool.sh --flag -c "text"\n',
            'bash "${tool}" --flag -c x\n',
            "bash -- ./tool.sh -c x\n",
            "bash -o pipefail ./tool.sh -c x\n",
            "sudo bash ./tool.sh -c x\n",
        ):
            with self.subTest(text=text):
                outcome = run_rule(Ban013, text)
                self.assertEqual(
                    (
                        outcome.applicable,
                        [
                            (finding.line, finding.column)
                            for finding in outcome.findings
                        ],
                    ),
                    (True, []),
                )

    def test_options_that_take_a_value_are_skipped(self):
        for text in (
            "bash -o pipefail -c x\n",
            "bash -O extglob -c x\n",
            "bash --rcfile f -c x\n",
            "bash +o pipefail -c x\n",
            "bash -eo pipefail -c x\n",
            "bash -ec x\n",
            "bash -co pipefail x\n",
            'sh -c "$cmd"\n',
        ):
            with self.subTest(text=text):
                outcome = run_rule(Ban013, text)
                self.assertEqual(
                    (
                        outcome.applicable,
                        [
                            (finding.line, finding.column)
                            for finding in outcome.findings
                        ],
                    ),
                    (True, [(1, 1)]),
                )
