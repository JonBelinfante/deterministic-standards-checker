# python-kind: test
"""Tests for QUO-001 (bashcheck/rules/quo.py).

Run from the repository root:  python3 -B -m unittest discover -s tests
-t . -v Findings are written as (line, column) of the expansion, in
bytes.
"""
import glob
from pathlib import Path
import unittest

from bashcheck.rules.quo import Quo001, Quo002, Quo003, Quo004, Quo005
from tests.helpers import DATA, ROOT, TESTDATA, run_rule, where as rule_where


def found(text):
    """Return where QUO-001 reports in the text.

    Args:
        text: The script text.

    Returns:
        The (line, column) of each finding.
    """
    return rule_where(Quo001, text)


def read(*parts):
    """Return the text of a file.

    Args:
        *parts: The parts of the path.

    Returns:
        The file text.
    """
    return Path(*parts).read_text(encoding="utf-8")


class WhatIsChecked(unittest.TestCase):
    def test_quoted_expansions_pass(self):
        self.assertEqual(
            found("""printf '%s\\n' "${x}" "$(date)" "$y" "a ${z} b"\n"""), []
        )

    def test_unquoted_variable_and_substitution(self):
        self.assertEqual(
            found("printf '%s\\n' ${x} $(date) $y\n"),
            [(1, 15), (1, 20), (1, 28)],
        )

    def test_the_command_word_itself(self):
        self.assertEqual(found("$cmd arg\n"), [(1, 1)])

    def test_backticks_are_command_substitutions(self):
        self.assertEqual(found("echo `date`\n"), [(1, 6)])

    def test_loop_lists(self):
        self.assertEqual(
            found(
                "for i in ${x}; do :; done\nselect s in $l; do break; done\n"
            ),
            [(1, 10), (2, 13)],
        )

    def test_loop_without_a_list_and_a_quoted_list(self):
        self.assertEqual(
            found('for i; do :; done\nfor i in "${x[@]}"; do :; done\n'), []
        )

    def test_redirect_targets_including_here_strings(self):
        self.assertEqual(
            found("cat < $f\ncat <<< $x\necho a > ${f}\n"),
            [(1, 7), (2, 9), (3, 10)],
        )

    def test_redirect_on_a_compound_command(self):
        self.assertEqual(
            found("while read -r l; do :; done < $f\n{ echo a; } > $g\n"),
            [(1, 31), (2, 15)],
        )

    def test_here_document_body_is_text(self):
        self.assertEqual(found("cat <<'EOF'\n$x\nEOF\n"), [])

    def test_commands_inside_an_unquoted_here_document_are_checked(self):
        self.assertEqual(found("cat <<EOF\n$x $(cmd $y)\nEOF\n"), [(2, 10)])

    def test_array_elements(self):
        self.assertEqual(
            found('a=($x)\na=("${x}")\na+=($x $y)\n'), [(1, 4), (3, 5), (3, 8)]
        )

    def test_array_elements_of_a_declaration(self):
        self.assertEqual(
            found(
                "declare -a b=($x)\nlocal -a c=($(cmd))\ndeclare "
                "-A m=([k]=$v)\n"
            ),
            [(1, 15), (2, 13), (3, 19)],
        )


class WhatIsExempt(unittest.TestCase):
    def test_plain_assignment_values(self):
        self.assertEqual(found("y=$x\ny=$(f)\nz=${a:-$b}\n"), [])

    def test_declaration_builtin_assignments(self):
        self.assertEqual(
            found(
                "local y=$x\nexport E=$x\nreadonly "
                "R=$(cmd)\ndeclare D=$x\ndeclare -n ref=$x\n"
            ),
            [],
        )

    def test_bare_argument_of_a_declaration_builtin_is_left_alone(self):
        # only array elements of a declaration are checked
        self.assertEqual(found("local $x\n"), [])

    def test_double_bracket_and_arithmetic(self):
        self.assertEqual(
            found(
                "[[ -n $x && $(f) == a ]]\n(( n = $x + 1 ))\necho "
                "$((x + 1))\nlet n=$x\n"
            ),
            [],
        )

    def test_case_subject_and_patterns(self):
        self.assertEqual(found("case $x in $y) : ;; esac\n"), [])

    def test_always_one_word_forms(self):
        self.assertEqual(found("echo ${#x} ${#x[@]} $# $? $$ $! ${#}\n"), [])

    def test_other_special_parameters_are_checked(self):
        self.assertEqual(
            found("echo $@ $* $0 $1 $-\n"),
            [(1, 6), (1, 9), (1, 12), (1, 15), (1, 18)],
        )

    def test_single_quotes_and_literal_text(self):
        self.assertEqual(found("echo '$x' \"$y\" plain ~ *.log\n"), [])


class Nesting(unittest.TestCase):
    def test_expansion_inside_another_is_reported_once(self):
        self.assertEqual(found("echo ${x:-${y:-$z}}\n"), [(1, 6)])

    def test_inside_double_quotes_is_quoted_whatever_is_inside(self):
        self.assertEqual(
            found('echo "${x:-$y}" "$(cmd $z)"\n'), [(1, 24)]
        )  # the $z is an argument of cmd

    def test_a_substitution_starts_a_new_context(self):
        self.assertEqual(
            found('echo "$(cmd "$y")"\necho "$(cmd $y)"\n'), [(2, 13)]
        )

    def test_unquoted_substitution_reports_the_outer_and_the_inner_command(
        self,
    ):
        self.assertEqual(found("echo ${x:-$(cmd $y)}\n"), [(1, 6), (1, 17)])

    def test_process_substitution_commands(self):
        self.assertEqual(found('diff <(sort $a) <(sort "$b")\n'), [(1, 13)])

    def test_pieces_of_one_word(self):
        self.assertEqual(
            found('echo pre$x post"$y" "a"$z"b"\n'), [(1, 9), (1, 24)]
        )

    def test_prefix_assignment_scalar_is_exempt_array_is_not(self):
        self.assertEqual(found("A=$x B=$(f) cmd\nA=($y)\n"), [(2, 4)])

    def test_wrappers_and_time(self):
        self.assertEqual(
            found("sudo $cmd\ntime $x\ncommand $y\n"), [(1, 6), (2, 6), (3, 9)]
        )

    def test_inside_functions_and_blocks(self):
        text = "f() {\n  if [[ -n $1 ]]; then\n    echo $1\n  fi\n}\n"
        self.assertEqual(found(text), [(3, 10)])


class Details(unittest.TestCase):
    def test_columns_are_bytes(self):
        self.assertEqual(found('echo "é" $x\n'), [(1, 11)])

    def test_position_inside_a_backtick_is_in_the_file(self):
        self.assertEqual(found("echo 1\necho `cmd $x`\n"), [(2, 6), (2, 11)])

    def test_findings_in_order_and_worded(self):
        text = "echo $b $a\n"
        fs = run_rule(Quo001, text).findings
        self.assertEqual(
            [(finding.line, finding.column) for finding in fs],
            [(1, 6), (1, 9)],
        )
        self.assertIn("not in double quotes", fs[0].detail)

    def test_same_input_same_output(self):
        text = "echo $b $(c) $a\n"
        self.assertEqual(found(text), found(text))


class AgainstTheProject(unittest.TestCase):
    root = ROOT

    def test_golden_cases(self):
        seen = 0
        for kind in ("pass", "fail"):
            for path in sorted(
                glob.glob(
                    str(Path(TESTDATA, "golden", "BSH-QUO-001", kind, "*.sh"))
                )
            ):
                seen += 1
                want = [
                    tuple(int(number) for number in word.split(":"))
                    for word in read(path[:-3] + ".expected").split()
                ]
                with self.subTest(case=Path(path).name):
                    self.assertEqual(found(read(path)), want)
        self.assertGreaterEqual(
            seen, 7
        )  # a floor, so adding golden cases never breaks it

    def test_reference_scripts_have_no_findings(self):
        paths = sorted(glob.glob(str(Path(TESTDATA, "comfort", "*.sh"))))
        paths.append(str(Path(TESTDATA, "format", "constructs.sh")))
        for path in paths:
            with self.subTest(file=Path(path).name):
                self.assertEqual(found(read(path)), [])

    def test_quoting_file_counts_are_stable(self):
        # Reviewed counts; this guards them against change.
        expected = {
            "arrays": 11,
            "builtins": 11,
            "contexts": 10,
            "exempt": 5,
            "heredocs": 2,
            "loops": 5,
            "nested": 10,
            "prefixes": 13,
            "redirects": 10,
            "words": 13,
        }
        for name, count in expected.items():
            with self.subTest(file=name):
                self.assertEqual(
                    len(found(read(DATA, "quoting", name + ".sh"))), count
                )


class Quo002Rule(unittest.TestCase):
    """BSH-QUO-002: Use `"$@"`."""

    def test_(self):
        outcome = run_rule(Quo002, "echo $@\n")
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

    def test_quoted_at(self):
        outcome = run_rule(Quo002, 'echo "$@"\n')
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

    def test_unquoted_star(self):
        outcome = run_rule(Quo002, "echo $*\n")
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

    def test_quoted_star(self):
        outcome = run_rule(Quo002, 'echo "$*"\n')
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

    def test_braced_at(self):
        outcome = run_rule(Quo002, "echo ${@}\n")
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

    def test_in_a_substitution_inside_quotes(self):
        outcome = run_rule(Quo002, 'echo "$(f $@)"\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 11)]),
        )

    def test_array(self):
        # a subscripted expansion such as ${a[@]} is not looked at
        outcome = run_rule(Quo002, 'echo "${a[@]}" ${a[@]}\n')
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

    def test_no_expansions(self):
        outcome = run_rule(Quo002, "echo a\n")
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


class Quo003Rule(unittest.TestCase):
    """Tests for BSH-QUO-003.

    Variables use braces (`"${name}"`), except positional and special
    parameters (`$1`, `$@`, `$?`, `$#`).
    """

    def test_unbraced(self):
        outcome = run_rule(Quo003, "echo $x\n")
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

    def test_braced(self):
        outcome = run_rule(Quo003, 'echo "${x}"\n')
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

    def test_positional_and_special(self):
        outcome = run_rule(Quo003, 'echo "$1" "$@" "$#" "$?"\n')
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

    def test_(self):
        outcome = run_rule(Quo003, "echo $_\n")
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

    def test_in_arithmetic(self):
        outcome = run_rule(Quo003, "echo $((x + $y))\n")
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

    def test_in_a_for_header(self):
        outcome = run_rule(Quo003, "for ((i = 0; i < $n; i++)); do :; done\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 18)]),
        )

    def test_none(self):
        outcome = run_rule(Quo003, "echo a\n")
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


class Quo004Rule(unittest.TestCase):
    """Tests for BSH-QUO-004.

    Single quotes for strings with no expansion; double quotes only when
    expanding.
    """

    def test_no_expansion(self):
        outcome = run_rule(Quo004, 'echo "plain"\n')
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

    def test_single_quotes(self):
        outcome = run_rule(Quo004, "echo 'plain'\n")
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

    def test_empty(self):
        outcome = run_rule(Quo004, 'echo ""\n')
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

    def test_holds_a_single_quote(self):
        outcome = run_rule(Quo004, """echo "it's"\n""")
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

    def test_escaped_dollar(self):
        outcome = run_rule(Quo004, 'echo "cost \\$5"\n')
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

    def test_expands(self):
        outcome = run_rule(Quo004, 'echo "a $x"\n')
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

    def test_none(self):
        outcome = run_rule(Quo004, "echo a\n")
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


class Quo005Rule(unittest.TestCase):
    """Tests for BSH-QUO-005.

    The right-hand side of `=~` is an unquoted expansion of a `readonly`
    pattern constant (`[[ "${v}" =~ ${INTEGER_PATTERN} ]]`), never an
    inline literal.
    """

    def test_constant(self):
        outcome = run_rule(Quo005, "readonly P='^a$'\n[[ $v =~ ${P} ]]\n")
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

    def test_inline_literal(self):
        outcome = run_rule(Quo005, "[[ $v =~ ^a$ ]]\n")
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

    def test_quoted_constant(self):
        outcome = run_rule(Quo005, 'readonly P=x\n[[ $v =~ "${P}" ]]\n')
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 10)]),
        )

    def test_not_readonly(self):
        outcome = run_rule(Quo005, "P=x\n[[ $v =~ ${P} ]]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 10)]),
        )

    def test_no_match_test(self):
        outcome = run_rule(Quo005, "[[ -n x ]]\n")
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
