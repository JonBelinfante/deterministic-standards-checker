# python-kind: test
"""Tests for FMT-001 to FMT-008 (bashcheck/rules/fmt.py).

Run from the repository root:  python3 -B -m unittest discover -s tests
-t . -v Findings are written as (rule, line); `where` also gives the
column.
"""
import glob
from pathlib import Path
import unittest

from bashcheck.rules.fmt import Fmt001, Fmt002, Fmt003, Fmt004, Fmt005
from bashcheck.rules.fmt_spacing import Fmt006, Fmt007, Fmt008
from tests.helpers import DATA, ROOT, TESTDATA, run_rules, where as rule_where

FMT = {
    f"FMT-00{index}": rule_class
    for index, rule_class in enumerate(
        [Fmt001, Fmt002, Fmt003, Fmt004, Fmt005, Fmt006, Fmt007, Fmt008], 1
    )
}


def found(text, rules=("FMT-001", "FMT-002")):
    """Return what the given rules find in the text.

    Args:
        text: The script text.
        rules: The identifiers of the rules to run.

    Returns:
        A (rule, line) pair for each finding.
    """
    return [
        (finding.rule, finding.line)
        for finding in run_rules([FMT[rule_name] for rule_name in rules], text)
    ]


def where(text, rule):
    """Return where one rule reports in the text.

    Args:
        text: The script text.
        rule: The rule identifier.

    Returns:
        The (line, column) of each finding.
    """
    return rule_where(FMT[rule], text)


def read(*parts):
    """Return the text of a file.

    Args:
        *parts: The parts of the path.

    Returns:
        The file text.
    """
    return Path(*parts).read_text(encoding="utf-8")


F1, F2 = "FMT-001", "FMT-002"


class Bodies(unittest.TestCase):
    """Tests for FMT-001.

    A body is two spaces deeper than the line holding its opener.
    """

    def test_correct_layout_has_no_findings(self):
        self.assertEqual(
            found("f() {\n  if true; then\n    echo a\n  fi\n}\n"), []
        )

    def test_function_body_four_spaces(self):
        self.assertEqual(found("f() {\n    echo a\n}\n"), [(F1, 2)])

    def test_nested_if_body_too_deep(self):
        self.assertEqual(
            found("if true; then\n  if true; then\n      echo a\n  fi\nfi\n"),
            [(F1, 3)],
        )

    def test_body_not_indented(self):
        self.assertEqual(found("f() {\necho a\n}\n"), [(F1, 2)])

    def test_loop_group_and_subshell_bodies(self):
        text = "while true; do\n echo a\ndone\n{\n echo b\n}\n(\n echo c\n)\n"
        self.assertEqual(found(text), [(F1, 2), (F1, 5), (F1, 8)])

    def test_top_level_command_must_start_in_column_one(self):
        self.assertEqual(found(" echo a\n"), [(F1, 1)])

    def test_indented_function_drags_only_its_own_line(self):
        self.assertEqual(found("  g() {\n  echo b\n}\n"), [(F1, 1)])

    def test_statement_sharing_the_opener_line_is_not_checked(self):
        self.assertEqual(found("if true; then echo a\n  echo b\nfi\n"), [])

    def test_one_line_constructs_are_left_to_the_other_rules(self):
        self.assertEqual(
            found(
                "if true; then echo a; fi\nwhile true; do break; "
                "done\nf() { echo a; }\n"
            ),
            [],
        )


class BodiesAroundOtherLines(unittest.TestCase):
    """Tests for FMT-001 on lines it leaves alone or measures apart."""

    def test_comments_are_not_checked_here(self):  # FMT-005
        self.assertEqual(found("f() {\n    # off\n  echo a\n}\n"), [])

    def test_continuation_lines_are_not_checked_here(self):  # FMT-004
        self.assertEqual(
            found("f() {\n  cat x |\n  sort |\n        uniq\n}\n"), []
        )

    def test_here_document_body_is_not_code(self):
        self.assertEqual(
            found("f() {\n  cat <<EOF\nat column one\n   and three\nEOF\n}\n"),
            [],
        )

    def test_text_inside_a_multi_line_string_is_not_code(self):
        self.assertEqual(
            found("f() {\n  printf '%s' \"a\n        b\"\n}\n"), []
        )

    def test_brace_on_its_own_line_still_measures_from_the_function_line(self):
        self.assertEqual(
            found("f()\n{\n    echo a\n  }\n"), [(F1, 3), (F2, 4)]
        )

    def test_commands_inside_a_multi_line_substitution(self):
        text = (
            'f() {\n  x="$(\n    if true; then\n        echo b\n    '
            'fi\n  )"\n}\n'
        )
        self.assertEqual(found(text), [(F1, 4)])

    def test_group_started_mid_line(self):
        self.assertEqual(found("true && {\n  echo c\n}\n"), [])
        self.assertEqual(found("true && {\n    echo c\n}\n"), [(F1, 2)])


class Closers(unittest.TestCase):
    """FMT-002: closers and dividers line up with their opener."""

    def test_fi_indented(self):
        self.assertEqual(found("if true; then\n  echo a\n  fi\n"), [(F2, 3)])

    def test_else_misaligned_costs_one_finding(self):
        # the golden case: the body of the else is right, so only the
        # else is reported
        self.assertEqual(
            found("if true; then\n  echo a\n  else\n  echo b\nfi\n"), [(F2, 3)]
        )

    def test_elif_and_else_line_up_with_if(self):
        self.assertEqual(
            found("if a; then\n  b\n  elif c; then\n  d\n else\n  e\nfi\n"),
            [(F2, 3), (F2, 5)],
        )

    def test_done_esac_brace_and_paren(self):
        text = (
            "while true; do\n  break\n  done\ncase x in\n  *) : ;;\n  "
            "esac\n(\n  :\n  )\n"
        )
        self.assertEqual(found(text), [(F2, 3), (F2, 6), (F2, 9)])

    def test_closer_on_the_same_line_is_not_checked(self):
        self.assertEqual(found("f() { echo a; }\n"), [])

    def test_closer_of_an_indented_block_follows_its_expected_place(self):
        # the if is four spaces deep in a function; its fi at four is
        # right for the fi, wrong for the if
        self.assertEqual(
            found("f() {\n    if true; then\n      :\n    fi\n}\n"),
            [(F1, 2), (F1, 3), (F2, 4)],
        )

    def test_then_and_do_on_their_own_line_are_not_this_rule(self):  # LAY-003
        self.assertEqual(found("if true\nthen\n  echo a\nfi\n"), [])


class CaseCommands(unittest.TestCase):
    CORRECT = (
        "case x in\n  a)\n    echo a\n    ;;\n  *)\n    echo b\n    ;;\nesac\n"
    )

    def test_correct_case(self):
        self.assertEqual(found(self.CORRECT), [])

    def test_patterns_at_the_case_indent(self):
        text = "case x in\na)\n  echo a\n  ;;\nesac\n"
        self.assertEqual(found(text), [(F1, 2), (F1, 3), (F2, 4)])

    def test_terminator_not_with_the_body(self):
        text = "case x in\n  a)\n    echo a\n  ;;\nesac\n"
        self.assertEqual(found(text), [(F2, 4)])

    def test_branch_body_too_deep(self):
        text = "case x in\n  a)\n      echo a\n    ;;\nesac\n"
        self.assertEqual(found(text), [(F1, 3)])

    def test_one_line_branch_is_not_checked(self):  # LAY-011
        self.assertEqual(
            found("case x in\n  a) echo a ;;\n  b) echo b ;;\nesac\n"), []
        )

    def test_nested_case_inside_a_branch(self):
        text = (
            "case x in\n  a)\n    case y in\n      b)\n        echo "
            "b\n        ;;\n    esac\n    ;;\nesac\n"
        )
        self.assertEqual(found(text), [])


class Conventions(unittest.TestCase):
    def test_tab_indentation_is_left_to_lay_001(self):
        self.assertEqual(found("f() {\n\techo a\n}\n"), [])

    def test_a_line_after_a_broken_continuation_is_left_to_wsp_007(self):
        self.assertEqual(found("echo a \\ \n  b\n"), [])

    def test_findings_are_in_line_order(self):
        result = found("if a; then\n    b\n  fi\n")
        self.assertEqual(result, sorted(result, key=lambda item: item[1]))

    def test_same_input_same_output(self):
        text = "f() {\n    echo a\n  }\n"
        self.assertEqual(found(text), found(text))

    def test_every_finding_says_what_is_wrong(self):
        text = "f() {\n    echo a\n}\n"
        finding = run_rules(list(FMT.values()), text)[0]
        self.assertEqual(
            (finding.col, finding.detail),
            (
                1,
                "a command in this block should be indented 2 spaces, found 4",
            ),
        )


def golden_cases():
    """Yield each golden case of the eight rules.

    Yields:
        The rule identifier and the path of the case.
    """
    for number in range(1, 9):
        rule = f"FMT-00{number}"
        for kind in ("pass", "fail"):
            pattern = Path(TESTDATA, "golden", f"BSH-{rule}", kind, "*.sh")
            for path in sorted(glob.glob(str(pattern))):
                yield rule, path


def mangled_cases():
    """Yield each reformatted variant.

    Yields:
        The kind of change and the path of the file.
    """
    for kind in ("indent4", "case-not-indented", "tabs"):
        pattern = Path(TESTDATA, "mangled", f"*.{kind}.sh")
        for path in sorted(glob.glob(str(pattern))):
            yield kind, path


class AgainstTheProject(unittest.TestCase):
    """The golden cases and reference scripts decide what is meant."""

    root = ROOT

    def test_golden_cases_of_all_eight_rules(self):
        seen = 0
        for rule, path in golden_cases():
            seen += 1
            want = [
                tuple(int(number) for number in word.split(":"))
                for word in read(path[:-3] + ".expected").split()
            ]
            with self.subTest(case=str(Path(path).relative_to(self.root))):
                self.assertEqual(where(read(path), rule), want)
        self.assertGreaterEqual(seen, 20)

    def test_reference_scripts_have_no_findings(self):
        paths = sorted(glob.glob(str(Path(TESTDATA, "comfort", "*.sh"))))
        paths.append(str(Path(TESTDATA, "format", "constructs.sh")))
        self.assertEqual(
            len(paths), 7
        )  # five comfort scripts, runtime.sh and the constructs file
        for path in paths:
            with self.subTest(file=Path(path).name):
                self.assertEqual(found(read(path)), [])

    def test_layout_scenarios_snapshot(self):
        expected = {
            "brace-next-line": [(F1, 7), (F2, 8)],
            "case-forms": [(F1, 7), (F2, 8), (F1, 9)],
            "comments": [],
            "deep": [],
            "multiline-string": [],
            "one-liners": [],
            "pipeline": [],
            "semicolon-bodies": [],
            "elif-chain": [(F2, 3), (F2, 5)],
            "group-redirect": [(F1, 4), (F1, 10)],
            "heredoc": [(F1, 7)],
            "nested-subshell": [(F1, 8), (F1, 9)],
            "substitution": [(F1, 7)],
            "then-on-next-line": [(F2, 4), (F1, 7)],
            "top-level": [(F1, 1), (F1, 5)],
        }
        for name, want in expected.items():
            with self.subTest(file=name):
                self.assertEqual(
                    found(read(str(Path(DATA, "layout", name + ".sh")))), want
                )

    def test_reformatted_variants_are_all_caught_where_indentation_differs(
        self,
    ):
        for kind, path in mangled_cases():
            with self.subTest(file=Path(path).name):
                text = read(path)
                result = found(text)
                if kind == "tabs":
                    self.assertEqual(result, [])  # LAY-001 owns tabs
                else:
                    self.assertTrue(result)


class Braces(unittest.TestCase):
    """Tests for FMT-003.

    name() { on one line; a group or multi-line subshell opens and
    closes on lines of its own.
    """

    def test_brace_on_the_next_line(self):
        self.assertEqual(where("f()\n{\n  echo a\n}\n", "FMT-003"), [(2, 1)])

    def test_group_written_on_one_line(self):
        self.assertEqual(where("{ echo a; echo b; }\n", "FMT-003"), [(1, 1)])

    def test_these_are_not_fmt_003(self):
        """These are not reported by FMT-003.

        A function body on the line of its brace, a group of one
        statement written on one line, and a closer attached to the last
        command are left to LAY-004, which reports them.
        """
        self.assertEqual(where("f() { echo a; }\n", "FMT-003"), [])
        self.assertEqual(where("{ a; }\n", "FMT-003"), [])
        self.assertEqual(where("h() {\n  echo h; }\n", "FMT-003"), [])
        self.assertEqual(where("(\n  cd /tmp\n  ls )\n", "FMT-003"), [])

    def test_correct_function_and_group(self):
        self.assertEqual(
            where("f() {\n  echo a\n}\n{\n  echo b\n}\n", "FMT-003"), []
        )

    def test_group_after_a_list_operator_is_fine(self):
        self.assertEqual(where("true && {\n  echo a\n}\n", "FMT-003"), [])

    def test_one_line_subshell_is_fine_a_multi_line_one_is_not_when_attached(
        self,
    ):
        self.assertEqual(where("( cd /tmp && ls )\n", "FMT-003"), [])
        self.assertEqual(where("( cd /tmp\n  ls\n)\n", "FMT-003"), [(1, 1)])


class Continuations(unittest.TestCase):
    """Tests for FMT-004.

    Continuation lines two spaces from the line that anchors them.
    """

    def test_backslash_continuation(self):
        self.assertEqual(where("cmd one \\\n    two\n", "FMT-004"), [(2, 1)])
        self.assertEqual(where("cmd one \\\n  two\n", "FMT-004"), [])

    def test_pipeline_stages(self):
        self.assertEqual(where("cmd a |\n    b |\n  c\n", "FMT-004"), [(2, 1)])

    def test_wrapped_stage_is_two_further_in(self):
        self.assertEqual(where("a |\n  b \\\n    c\n", "FMT-004"), [])
        self.assertEqual(where("a |\n  b \\\n  c\n", "FMT-004"), [(3, 1)])

    def test_wrap_after_an_and_list_item_on_the_same_line(self):
        self.assertEqual(where("y \\\n  z && w \\\n  v\n", "FMT-004"), [])
        self.assertEqual(
            where("y \\\n  z && w \\\n      v\n", "FMT-004"), [(3, 1)]
        )

    def test_condition_and_loop_list_continuations(self):
        self.assertEqual(where("if a &&\n  b; then\n  :\nfi\n", "FMT-004"), [])
        self.assertEqual(
            where("if a &&\n      b; then\n  :\nfi\n", "FMT-004"), [(2, 1)]
        )
        self.assertEqual(
            where("for i in a \\\n  b; do\n  :\ndone\n", "FMT-004"), []
        )

    def test_redirect_on_a_continuation_line(self):
        self.assertEqual(
            where("echo hi \\\n  > out \\\n    2> err\n", "FMT-004"), [(3, 1)]
        )

    def test_each_bad_line_is_reported_not_just_the_first(self):
        self.assertEqual(
            where("a |\n    b |\n    c\n", "FMT-004"), [(2, 1), (3, 1)]
        )

    def test_an_operator_starting_a_line_is_reported_on_the_line_before(self):
        """Check an operator starting a line is reported on the line.

        Check that operator starting the line is reported at the end of
        the line before.
        """
        self.assertEqual(where("cmd a \\\n  | b\n", "FMT-004"), [(1, 6)])

    def test_a_run_of_operator_first_lines_is_reported_once(self):
        self.assertEqual(
            where("cmd a \\\n  | b \\\n  | c\n", "FMT-004"), [(1, 6)]
        )

    def test_a_misindented_operator_first_line_adds_the_operator_position(
        self,
    ):
        """Check a misindented operator first line adds the operator.

        Check that operator first line that is also misindented adds the
        operator position.
        """
        self.assertEqual(
            where("cmd a \\\n      | b\n", "FMT-004"), [(1, 6), (2, 7)]
        )


class Comments(unittest.TestCase):
    """FMT-005: a comment is indented like the code under it."""

    def test_before_a_statement_and_a_pattern(self):
        self.assertEqual(
            where("f() {\n# note\n  echo a\n}\n", "FMT-005"), [(2, 1)]
        )
        self.assertEqual(
            where("case x in\n# c\n  a)\n    :\n    ;;\nesac\n", "FMT-005"),
            [(2, 1)],
        )

    def test_before_a_terminator_is_indented_with_it(self):
        self.assertEqual(
            where("case x in\n  a)\n    :\n  # c\n    ;;\nesac\n", "FMT-005"),
            [(4, 1)],
        )

    def test_before_else_elif_fi_either_the_closer_or_the_body_indent(self):
        for word, rest in (
            ("else", "  :\nfi\n"),
            ("elif b; then", "  :\nfi\n"),
            ("fi", ""),
        ):
            for indent, bad in (("", False), ("  ", False), ("    ", True)):
                text = f"if a; then\n  :\n{indent}# c\n{word}\n{rest}"
                with self.subTest(word=word, indent=len(indent)):
                    self.assertEqual(bool(where(text, "FMT-005")), bad)

    def test_before_done_brace_and_paren_the_body_indent(self):
        for text in (
            "while a; do\n  :\n{c}# c\ndone\n",
            "f() {\n  :\n{c}# c\n}\n",
            "(\n  :\n{c}# c\n)\n",
        ):
            self.assertEqual(where(text.replace("{c}", "  "), "FMT-005"), [])
            self.assertEqual(len(where(text.replace("{c}", ""), "FMT-005")), 1)

    def test_before_esac_the_pattern_or_branch_body_indent(self):
        for indent, bad in (
            ("", True),
            ("  ", False),
            ("    ", False),
            ("      ", True),
        ):
            text = f"case x in\n  a)\n    :\n    ;;\n{indent}# c\nesac\n"
            self.assertEqual(bool(where(text, "FMT-005")), bad, indent)

    def test_after_a_blank_line_the_next_code_line_still_counts(self):
        self.assertEqual(
            where("f() {\n  :\n\n    # c\n  :\n}\n", "FMT-005"), [(4, 1)]
        )

    def test_end_of_file_and_trailing_comments(self):
        self.assertEqual(where(":\n # c\n", "FMT-005"), [(2, 1)])
        self.assertEqual(where("echo a # trailing\n", "FMT-005"), [])


class Wrapped(unittest.TestCase):
    """FMT-006: one argument on each continuation line."""

    def test_two_arguments_on_a_line(self):
        self.assertEqual(
            where("mycmd --one \\\n  --two --three\n", "FMT-006"), [(2, 1)]
        )

    def test_option_and_value_may_share_a_line(self):
        self.assertEqual(
            where(
                'mycmd \\\n  --first "${1}" \\\n  --second "${2}"\n', "FMT-006"
            ),
            [],
        )

    def test_two_options_are_not_an_option_and_value(self):
        self.assertEqual(where("cmd -a \\\n  -b\n", "FMT-006"), [])
        self.assertEqual(where("cmd \\\n  -a -b\n", "FMT-006"), [(2, 1)])

    def test_three_words_and_a_quoted_value(self):
        self.assertEqual(where("mycmd a \\\n  b c d\n", "FMT-006"), [(2, 1)])
        self.assertEqual(where("cmd \\\n  -x 'a b' \\\n  -y\n", "FMT-006"), [])

    def test_prefix_assignments_are_on_the_first_line(self):
        self.assertEqual(where("A=1 B=2 \\\n  mycmd x\n", "FMT-006"), [(2, 1)])

    def test_a_command_on_one_line_is_not_wrapped(self):
        self.assertEqual(where("cmd a b c d e f g\n", "FMT-006"), [])


class Arrays(unittest.TestCase):
    """FMT-007: name=(a b c)."""

    def test_correct_forms(self):
        for text in (
            "a=(1 2 3)\n",
            "a=()\n",
            "a+=(x y)\n",
            "d=(\n  one\n  two\n)\n",
        ):
            self.assertEqual(where(text, "FMT-007"), [], text)

    def test_a_tab_between_elements(self):
        self.assertEqual(where("a=(1\t2)\n", "FMT-007"), [(1, 5)])

    def test_space_after_open_before_close_and_doubled(self):
        self.assertEqual(where("a=( 1 2 3)\n", "FMT-007"), [(1, 4)])
        self.assertEqual(where("a=(1 2 3 )\n", "FMT-007"), [(1, 9)])
        self.assertEqual(where("a=(1  2 3)\n", "FMT-007"), [(1, 6)])

    def test_empty_array_with_spaces(self):
        self.assertEqual(where("a=(  )\n", "FMT-007"), [(1, 4)])
        self.assertEqual(where("a=( )\n", "FMT-007"), [(1, 4)])

    def test_one_finding_per_line_the_first_fault(self):
        self.assertEqual(where("a=(  1  2  )\n", "FMT-007"), [(1, 4)])

    def test_elements_with_quotes_and_substitutions(self):
        self.assertEqual(
            where('declare -a b=( "x y" $(cmd) )\n', "FMT-007"), [(1, 15)]
        )
        self.assertEqual(where('declare -a b=("x y" $(cmd))\n', "FMT-007"), [])

    def test_multi_line_array_indentation_is_fmt_001_and_fmt_002(self):
        text = "e=(\n    wide\n   narrow\n )\n"
        self.assertEqual(found(text), [(F1, 2), (F1, 3), (F2, 4)])
        self.assertEqual(where(text, "FMT-007"), [])


class Spacing(unittest.TestCase):
    """FMT-008: `; then` and `; do`, and case pattern lists."""

    def test_space_before_semicolon(self):
        self.assertEqual(
            where("if true ; then\n  :\nfi\n", "FMT-008"), [(1, 8)]
        )

    def test_no_space_after_semicolon(self):
        self.assertEqual(where("if true;then\n  :\nfi\n", "FMT-008"), [(1, 9)])

    def test_both_faults_report_the_first(self):
        self.assertEqual(
            where("for i in 1 2 ;do\n  :\ndone\n", "FMT-008"), [(1, 13)]
        )

    def test_semicolon_between_commands_is_lay_004s(self):
        self.assertEqual(where("echo a ;\necho a ; echo b\n", "FMT-008"), [])

    def test_semicolon_in_a_string_or_arithmetic_for(self):
        self.assertEqual(
            where(
                "echo ';' \"a ; b\"\nfor ((i = 0; i < 3; i++)); do :; done\n",
                "FMT-008",
            ),
            [],
        )

    def test_case_pattern_space_before_paren(self):
        self.assertEqual(
            where("case x in\n  a )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )
        self.assertEqual(
            where("case x in\n  * )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )

    def test_case_pattern_list_spacing(self):
        self.assertEqual(
            where("case x in\n  b|c)\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 4)],
        )
        self.assertEqual(
            where("case x in\n  d |e )\n    :\n    ;;\nesac\n", "FMT-008"),
            [(2, 6)],
        )
        self.assertEqual(
            where("case x in\n  f | g)\n    :\n    ;;\nesac\n", "FMT-008"), []
        )


class IsolatedCases(unittest.TestCase):
    """One construct per file, so each result stands alone.

    The results are in tests/data/cases/expected.txt.
    """

    def test_every_case_matches_the_reviewed_results(self):
        with open(
            str(Path(DATA, "cases", "expected.txt")), encoding="utf-8"
        ) as handle:
            expected = dict(
                line.rstrip("\n").split(": ", 1)
                for line in handle
                if line.strip()
            )
        names = sorted(
            Path(path).name[:-3]
            for path in glob.glob(str(Path(DATA, "cases", "*.sh")))
        )
        self.assertEqual(names, sorted(expected))
        self.assertGreaterEqual(len(names), 81)
        for name in names:
            text = read(str(Path(DATA, "cases", name + ".sh")))
            got = " ".join(
                f"{finding.rule}@{finding.line}:{finding.col}"
                for finding in run_rules(list(FMT.values()), text)
            )
            with self.subTest(case=name):
                self.assertEqual(got, expected[name])


class Conventions2(unittest.TestCase):
    def test_a_line_after_a_broken_continuation_reads_as_a_continuation(self):
        rules = ("FMT-001", "FMT-002", "FMT-004")
        self.assertEqual(found("echo a \\ \nb\n", rules), [])
        self.assertEqual(
            found("echo a \\ \n  b\n", rules), [("FMT-004", 2)]
        )  # the golden case for WSP-007

    def test_spacing_findings_are_one_per_line(self):
        findings = run_rules(list(FMT.values()), "if true ;then\n  :\nfi\n")
        self.assertEqual(
            [
                (finding.rule, finding.line)
                for finding in findings
                if finding.rule in ("FMT-007", "FMT-008")
            ],
            [("FMT-008", 1)],
        )
