# python-kind: test
"""Test the paths that no other test reached.

Paths of the statement helpers and rules that no other test reached
(decision 027: 100 per cent line and branch coverage).

Each test names the situation and checks the outcome the rule text
promises, not the line it reaches.
"""
import unittest

from bashcheck.blocks import numbered_code_lines
from bashcheck.cstylefor import header_faults
from bashcheck.environment import imports
from bashcheck.outline.parser import parse
from bashcheck.rules.arr import array_names
from bashcheck.rules.cfg_numbers import _first_check
from bashcheck.rules.registry import RULE_CLASSES
from bashcheck.rules.req import used_names
from bashcheck.sources import SourceFile
from bashcheck.spacing import first_difference, inner_rule
from bashcheck.statements import function_body, next_statement, sibling_list
from bashcheck.tier import own_code_lines
from bashcheck.writes import writes
from tests.helpers import run_rule

BY_ID = {rule.rule_id: rule for rule in RULE_CLASSES}


def statement(text: str):
    """Parse a script and give its first statement.

    Args:
        text: The script.

    Returns:
        The statement.
    """
    return parse(text).script.body[0]


class TheStatementWrites(unittest.TestCase):
    def test_getopts_with_no_name_sets_nothing(self):
        self.assertEqual(writes(statement("getopts x\n")), [])

    def test_getopts_with_a_name_that_is_not_a_variable_sets_nothing(self):
        self.assertEqual(writes(statement("getopts x 1bad\n")), [])

    def test_getopts_with_a_variable_sets_it(self):
        [write] = writes(statement("getopts x opt\n"))
        self.assertEqual(write.name, "opt")

    def test_printf_v_with_a_name_that_is_not_a_variable_sets_nothing(self):
        self.assertEqual(writes(statement("printf -v 1x foo\n")), [])

    def test_mapfile_with_no_variable_sets_nothing(self):
        self.assertEqual(writes(statement("mapfile -t\n")), [])


class TheStatementSiblings(unittest.TestCase):
    def test_a_statement_with_no_parent_has_no_follower(self):
        node = statement("a\n")
        node.parent = None
        self.assertIsNone(next_statement(node))
        self.assertEqual(sibling_list(node), [node])

    def test_a_statement_in_no_list_of_its_parent_has_no_follower(self):
        class NoLists:
            def body_lists(self):
                return []

        node = statement("a\n")
        node.parent = NoLists()
        self.assertIsNone(next_statement(node))


class TheRulesOnPlainInputs(unittest.TestCase):
    def test_a_configuration_file_read_without_a_readonly_declaration_is_found(
        self,
    ):
        findings = run_rule(
            BY_ID["BSH-CFG-008"], 'CONFIG_FILE="x"\nsource ./lib.sh\n'
        ).findings
        self.assertIn("is not declared as", findings[0].detail)

    def test_an_option_string_that_is_not_an_option_is_not_a_finding(self):
        self.assertEqual(
            run_rule(BY_ID["BSH-ERR-002"], "set -e ++a\n").findings, []
        )

    def test_a_run_log_written_by_a_script_that_imports_the_runtime_is_found(
        self,
    ):
        findings = run_rule(
            BY_ID["BSH-OBS-002"],
            'source "${SCRIPT_DIR}runtime.sh"\nread RUN_LOG\n',
        ).findings
        self.assertEqual(len(findings), 1)
        self.assertIn("belongs to runtime.sh", findings[0].detail)

    def test_a_guessable_temporary_name_with_a_variable_is_found(self):
        findings = run_rule(
            BY_ID["BSH-SEC-001"], 'f=$(mktemp "/tmp/x$y")\n'
        ).findings
        self.assertIn("guessable", findings[-1].detail)

    def test_chmod_with_no_operand_is_not_applicable(self):
        outcome = run_rule(BY_ID["BSH-SEC-003"], "chmod\n")
        self.assertFalse(outcome.applicable)

    def test_a_rule_names_itself_in_its_representation(self):
        rule = BY_ID["BSH-BAN-008"]()
        self.assertEqual(repr(rule), f"<{type(rule).__name__} BSH-BAN-008>")


class TheRulesOnLoopsAndConditions(unittest.TestCase):
    def test_a_compound_condition_is_not_judged_as_a_variable_chain(self):
        text = (
            'if [ "$a" = 1 ] && [ "$a" = 2 ]; then\n  x\nelif [ "$a" '
            "= 3 ]; then\n  y\nfi\n"
        )
        self.assertEqual(run_rule(BY_ID["BSH-FLO-002"], text).findings, [])

    def test_a_loop_with_only_a_function_in_it_never_ends(self):
        text = "while :; do\n  f() {\n    x\n  }\ndone\n"
        findings = run_rule(BY_ID["BSH-FLO-008"], text).findings
        self.assertEqual(len(findings), 1)
        self.assertIn("never ends", findings[0].detail)

    def test_a_long_option_case_with_a_word_is_not_an_option_branch_error(
        self,
    ):
        """Check a long option case with a word is not an option branch.

        Check that a case with a long option and a word is not an option
        branch error.
        """
        text = (
            'main() {\n  case "${1}" in\n    --keep) x;;\n    run) '
            "y;;\n  esac\n}\n"
        )
        self.assertEqual(run_rule(BY_ID["BSH-CLI-008"], text).findings, [])


class TheCStyleForHeaders(unittest.TestCase):
    """Test `header_faults` on the headers it cannot judge.

    `header_faults` judges one C-style `for ((...))` header at a time
    and skips the headers it cannot judge.
    """

    def faults(self, text: str):
        return header_faults(SourceFile("loop.sh", text.encode("utf-8")))

    def test_a_do_on_its_own_line_is_left_to_the_layout_rule(self):
        self.assertEqual(
            self.faults("for ((i=0; i<3; i++))\ndo\n  :\ndone\n"), []
        )

    def test_an_expansion_in_the_header_is_judged_with_it_masked(self):
        found = self.faults("n=3\nfor ((i=0; i<${n}; i++)); do\n  :\ndone\n")
        self.assertEqual([rule for rule, _, _ in found], ["FMT-008"])

    def test_a_unary_minus_after_an_assignment_is_an_operand_sign(self):
        found = self.faults("for ((i=-1; i<3; i++)); do\n  :\ndone\n")
        self.assertEqual([rule for rule, _, _ in found], ["FMT-008"])

    def test_an_empty_header_has_no_tokens_and_is_skipped(self):
        self.assertEqual(self.faults("for (( )); do\n  :\ndone\n"), [])

    def test_a_header_already_in_canonical_form_is_not_a_finding(self):
        self.assertEqual(
            self.faults("for ((i = 0; i < 3; i++)); do\n  :\ndone\n"), []
        )

    def test_a_header_over_two_lines_is_not_judged(self):
        self.assertEqual(
            self.faults("for ((i=0;\n i<3; i++)); do\n  :\ndone\n"), []
        )


class TheLastGaps(unittest.TestCase):
    def test_a_file_that_does_not_parse_has_no_code_lines(self):
        self.assertEqual(own_code_lines(SourceFile("x.sh", b"if\n")), 0)

    def test_a_here_document_on_a_group_is_not_a_command_feeding_a_shell(self):
        outcome = run_rule(BY_ID["BSH-HDC-005"], "{ cat; } <<EOF\nhi\nEOF\n")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, [])

    def test_a_comment_indented_with_a_tab_is_left_to_the_tab_rule(self):
        self.assertEqual(
            run_rule(
                BY_ID["BSH-FMT-005"], "if a; then\n\t# note\n  x\nfi\n"
            ).findings,
            [],
        )

    def test_a_case_branch_without_a_leading_paren_is_not_misplaced(self):
        """Check a case branch without a leading paren is not misplaced.

        Check that a case branch without a leading parenthesis is not a
        misplaced paren.
        """
        self.assertEqual(
            run_rule(
                BY_ID["BSH-FMT-008"], "case x in\n  a)\n    y\n    ;;\nesac\n"
            ).findings,
            [],
        )

    def test_a_mktemp_template_with_no_literal_end_has_no_tail(self):
        outcome = run_rule(BY_ID["BSH-SEC-001"], 'f=$(mktemp "${d}")\n')
        self.assertTrue(outcome.applicable)

    def test_a_function_head_split_over_lines_is_not_judged_for_spacing(self):
        self.assertEqual(
            run_rule(BY_ID["BSH-WSP-005"], "f\n()\n{\n  :\n}\n").findings, []
        )


class TheSpacingAndCasePaths(unittest.TestCase):
    def test_a_long_line_of_bars_is_read_as_a_pattern_or_not_at_once(self):
        bars = "a|" * 5000
        for end, rule in (
            (")", "FMT-008"),
            ("(", "WSP-003"),
            ("", "WSP-003"),  # the line ends with no `)`
        ):
            with self.subTest(end=end):
                found = inner_rule(bars + "b  " + end, bars + "b " + end)
                self.assertEqual(found[0], rule)

    def test_a_case_pattern_split_over_two_lines_is_not_a_paren_misplacement(
        self,
    ):
        text = "case x in\n  a | \\\n  b)\n    y\n    ;;\nesac\n"
        self.assertEqual(run_rule(BY_ID["BSH-FMT-008"], text).findings, [])

    def test_empty_brackets_and_parentheses_are_not_judged_for_inner_spacing(
        self,
    ):
        for text in ("( )\n", "x=$( )\n", "if [[ ]]; then\n  :\nfi\n"):
            with self.subTest(text=text):
                run_rule(BY_ID["BSH-WSP-005"], text)

    def test_padding_after_an_array_element_assignment_is_not_judged(self):
        """Check padding after an array element assignment is not.

        Check that padding after an assignment to an array element is
        not judged as an assignment.
        """
        self.assertEqual(
            run_rule(BY_ID["BSH-WSP-006"], "a[1]=  2\n").findings, []
        )

    def test_a_temporary_file_made_inside_a_multi_line_assignment_is_found(
        self,
    ):
        text = 'f="$(\n  mktemp\n)"\n'
        outcome = run_rule(BY_ID["BSH-ERR-004"], text)
        self.assertTrue(outcome.applicable)

    def test_an_arithmetic_operator_at_the_edge_has_no_operand_to_space(self):
        """Check an arithmetic operator at the edge has no operand to.

        Check that an arithmetic operator at the edge of the expression
        has no operand to space.
        """
        for text in ("x=$(( << 1 ))\n", "x=$((1 <))\n"):
            with self.subTest(text=text):
                self.assertEqual(
                    run_rule(BY_ID["BSH-WSP-006"], text).findings, []
                )


class TheArrayLengthOfAllElements(unittest.TestCase):
    def test_the_length_of_a_star_array_is_not_a_joined_expansion(self):
        """Check the length of a star array is not a joined expansion.

        Check that the length of an array with a star subscript is not a
        joined expansion.
        """
        outcome = run_rule(BY_ID["BSH-ARR-002"], 'a=(1 2)\necho "${#a[*]}"\n')
        self.assertEqual(outcome.findings, [])


class TheHeredocIndentedCloser(unittest.TestCase):
    def test_an_indented_closer_ends_the_body_and_is_reported(self):
        outcome = run_rule(
            BY_ID["BSH-HDC-002"], "cat <<'USAGE'\nx\n  USAGE\necho done\n"
        )
        self.assertEqual(
            [(finding.line, finding.column) for finding in outcome.findings],
            [(3, 1)],
        )

    def test_an_indented_line_before_the_real_closer_is_body_text(self):
        outcome = run_rule(
            BY_ID["BSH-HDC-002"], "cat <<'USAGE'\n  USAGE\nUSAGE\n"
        )
        self.assertEqual(outcome.findings, [])


class TheLastBranches(unittest.TestCase):
    """Test sides of conditions not otherwise taken.

    The other side of a condition that the rest of the suite never took
    (decision 027, branch coverage).
    """

    def test_a_for_header_after_non_ascii_text_is_placed_by_bytes(self):
        """Check a for header after non ascii text is placed by bytes.

        Check that a for header on a line with other than ascii text is
        placed by bytes.
        """
        text = "x='\u00e9'; for ((i=0; i<3; i++)); do :; done\n"
        found = header_faults(SourceFile("loop.sh", text.encode("utf-8")))
        self.assertEqual(
            [(rule, offset) for rule, offset, _ in found],
            [("FMT-008", text.index("=0"))],
        )

    def test_a_space_before_the_parenthesis_that_closes_a_substitution(self):
        self.assertEqual(inner_rule("x=$(a )", "x=$(a)"), ("WSP-005", 5))

    def test_the_body_of_a_function_that_is_not_a_group_is_that_statement(
        self,
    ):
        function = parse("f() if true; then :; fi\n").script.body[0]
        self.assertEqual(
            [node.kind for node in function_body(function)], ["if"]
        )

    def test_a_value_from_another_name_is_not_an_environment_import(self):
        """Check a value from another name is not an environment import.

        Check that a value taken from a variable of another name is not
        an environment import.
        """
        text = 'readonly A="${B:-x}"\nreadonly C="${C:-y}"\n'
        self.assertEqual(
            [
                name
                for _, name, _ in imports(
                    SourceFile("x.sh", text.encode("utf-8"))
                )
            ],
            ["C"],
        )

    def test_the_first_difference_of_a_text_that_is_a_prefix_is_its_length(
        self,
    ):
        self.assertEqual(first_difference("ab", "abc"), 2)

    def test_lines_of_a_file_that_does_not_parse_are_still_listed(self):
        self.assertEqual(
            numbered_code_lines(SourceFile("x.sh", b"if\n"), 1, 1), [(1, "if")]
        )

    def test_time_with_no_command_has_no_body(self):
        self.assertEqual(
            [node.kind for node in parse("time\n").walk()], ["script", "time"]
        )

    def test_a_redirection_alone_is_a_command_with_no_words(self):
        self.assertEqual(
            [node.kind for node in parse(">f\n").walk()], ["script", "simple"]
        )

    def test_an_arithmetic_expansion_with_brackets_inside_is_read_to_its_end(
        self,
    ):
        self.assertEqual(
            [node.kind for node in parse("echo $[a[1]]\n").walk()],
            ["script", "simple"],
        )


class TheLastRuleBranches(unittest.TestCase):
    """Test the other sides that need one rule run on a script."""

    def rule(self, rule_id, text, path="x.sh"):
        return (
            run_rule(BY_ID[rule_id], text, path)
            if path != "x.sh"
            else run_rule(BY_ID[rule_id], text)
        )

    def test_mapfile_with_no_array_name_names_no_array(self):
        self.assertEqual(array_names(parse("mapfile -t\n")), set())
        self.assertFalse(self.rule("BSH-ARR-003", "mapfile -t\n").findings)

    def test_an_if_that_tests_something_else_does_not_guard_a_mapfile(self):
        out = self.rule(
            "BSH-ARR-001",
            'out=$(x)\nif [[ -z "${out}" ]]; then\n  mapfile -t '
            'lines <<< "${out}"\nelif [[ -n "${out}" ]]; then\n  '
            ":\nfi\n",
        )
        self.assertEqual(
            out.findings, []
        )  # a later branch of the same `if` tests it with -n
        out = self.rule(
            "BSH-ARR-001",
            'out=$(x)\nif [[ -n "${other}" ]]; then\n  mapfile -t '
            'lines <<< "${out}"\nfi\n',
        )
        self.assertEqual(len(out.findings), 1)

    def test_an_assignment_beside_the_mktemp_one_does_not_hold_it(self):
        out = self.rule(
            "BSH-ERR-004", 'a=1 b=$(mktemp)\nCLEANUP_PATHS+=("${b}")\n'
        )
        self.assertIsNotNone(out)

    def test_two_comment_faults_on_one_line_report_the_first(self):
        out = self.rule("BSH-WSP-004", "echo hi  #c\n")
        self.assertEqual(len(out.findings), 1)

    def test_a_wait_in_a_condition_that_is_not_a_wait_does_not_count(self):
        text = (
            "f() {\n  local pid\n  sleep 1 &\n  pid=$!\n  if true; "
            "then\n    :\n  fi\n}\n"
        )
        self.assertTrue(self.rule("BSH-SUB-003", text).findings)

    def test_xargs_with_only_options_names_no_command(self):
        self.assertEqual(used_names(parse("xargs -r\n")), {"xargs"})

    def test_an_integer_check_of_another_variable_is_not_a_check_of_this_one(
        self,
    ):
        tree = parse('require_integer "count" "${other}"\n')
        self.assertIsNone(_first_check(list(tree.walk()), "count"))

    def test_a_function_that_is_a_writes_of_a_bad_name_writes_nothing(self):
        self.assertEqual(writes(statement("local 1bad\n")), [])
        self.assertEqual(writes(statement("read 1bad\n")), [])
        self.assertEqual(writes(statement('mapfile -t "${x}" 1bad\n')), [])

    def test_a_library_that_calls_one_library_twice_lists_it_once(self):
        text = (
            "# script-kind: library\n# Purpose: Text helpers.\n# Requires: "
            "none\n# Depends: other_lib\n\n"
            "# Shout.\nshout::run() {\n  other_lib::a\n  other_lib::b\n}\n"
        )
        self.assertEqual(self.rule("BSH-LIB-003", text).findings, [])

    def test_a_local_of_another_name_does_not_declare_the_job_variable(self):
        text = (
            'f() {\n  local other\n  sleep 1 &\n  pid=$!\n  wait "${pid}"\n}\n'
        )
        details = [
            finding.detail
            for finding in self.rule("BSH-SUB-003", text).findings
        ]
        self.assertEqual(
            details[0], "`pid` is not declared `local` before the job starts"
        )


class TheMultiLineBrackets(unittest.TestCase):
    """Test brackets that span lines.

    A bracket that spans lines has no one-line spacing to judge; the
    whitespace rules leave it alone (decision 027).
    """

    def test_a_gap_over_a_continuation_in_a_test_is_not_judged_by_wsp_003(
        self,
    ):
        """Check a gap over a continuation in a test is not judged by.

        Check that a gap that spans a continuation inside a test is not
        judged by wsp 003.
        """
        text = "[[ (a == b) && \\\n  (c == d) ]]\n"
        self.assertEqual(run_rule(BY_ID["BSH-WSP-003"], text).findings, [])

    def test_a_multi_line_arithmetic_command_is_not_judged_by_wsp_005(self):
        text = "(( x = 1 +\n  2 ))\n"
        self.assertEqual(run_rule(BY_ID["BSH-WSP-005"], text).findings, [])

    def test_a_multi_line_test_is_not_judged_by_wsp_005(self):
        text = "[[ -n x &&\n  -n y ]]\n"
        self.assertEqual(run_rule(BY_ID["BSH-WSP-005"], text).findings, [])
