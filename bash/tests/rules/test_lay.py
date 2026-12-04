# python-kind: test
"""Tests for LAY-001 to LAY-011 (bashcheck/rules/lay.py).

One class per rule, each scenario run on its own.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v
"""
import unittest

from bashcheck.rules.lay import Lay001, Lay002
from bashcheck.rules.lay_chains import Lay008, Lay009, Lay010, Lay011
from bashcheck.rules.lay_limits import Lay003, Lay004, Lay005, Lay006, Lay007
from tests.helpers import run_rule


class Lay001Rule(unittest.TestCase):
    """BSH-LAY-001: Indent with spaces."""

    def test_tab(self):
        outcome = run_rule(Lay001, "f() {\n\t:\n}\n")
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

    def test_tab_in_string(self):
        outcome = run_rule(Lay001, 'echo "a\tb"\n')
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

    def test_tab_in_heredoc(self):
        outcome = run_rule(Lay001, "cat <<EOF\n\tx\nEOF\n")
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

    def test_tab_before_the_terminator_of(self):
        outcome = run_rule(Lay001, "cat <<-EOF\n\tx\n\tEOF\n")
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

    def test_tab_inline(self):
        outcome = run_rule(Lay001, "echo a\tb\n")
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

    def test_spaces(self):
        outcome = run_rule(Lay001, "f() {\n  :\n}\n")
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
        outcome = run_rule(Lay001, "")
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


class Lay002Rule(unittest.TestCase):
    """Tests for BSH-LAY-002.

    Top-level groups are separated by exactly one blank line, and there
    is none inside a group.
    """

    def test_functions_touching(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(4, 1)]),
        )

    def test_functions_separated(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n\ng() {\n  :\n}\n")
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

    def test_two_blanks(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n\n\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(6, 1)]),
        )

    def test_comment_belongs_below(self):
        outcome = run_rule(Lay002, "f() {\n  :\n}\n# about g\ng() {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(5, 1)]),
        )

    def test_env_then_constant(self):
        outcome = run_rule(Lay002, 'readonly A="${A:-1}"\nreadonly B=2\n')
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

    def test_env_block(self):
        outcome = run_rule(
            Lay002, 'readonly A="${A:-1}"\nreadonly B="${B:-2}"\n'
        )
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

    def test_blank_inside_a_group(self):
        outcome = run_rule(
            Lay002, 'readonly A="${A:-1}"\n\nreadonly B="${B:-2}"\n'
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(3, 1)]),
        )

    def test_traps_and_entry(self):
        outcome = run_rule(Lay002, 'trap f EXIT\nmain "$@"\n')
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

    def test_guard_then_set(self):
        outcome = run_rule(
            Lay002,
            "if (( BASH_VERSINFO[0] < 4 )); then\n  exit 1\nfi\nset -e\n",
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(4, 1)]),
        )

    def test_one_statement(self):
        outcome = run_rule(Lay002, "echo a\n")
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

    def test_state(self):
        outcome = run_rule(
            Lay002, "declare RUN_LOG=''\ndeclare -a CLEANUP_PATHS=()\n"
        )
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


class Lay003Rule(unittest.TestCase):
    """Tests for BSH-LAY-003.

    `then` and `do` share the line with `if`, `while`, `for` (`; then`):
    neither starts a line of its own.
    """

    def test_then(self):
        outcome = run_rule(Lay003, "if a\nthen\n  :\nfi\n")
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

    def test_do(self):
        outcome = run_rule(Lay003, "while a\ndo\n  :\ndone\n")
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

    def test_for_do(self):
        outcome = run_rule(Lay003, "for i in a\ndo\n  :\ndone\n")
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

    def test_elif_then(self):
        outcome = run_rule(Lay003, "if a; then\n  :\nelif b\nthen\n  :\nfi\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(4, 1)]),
        )

    def test_fine(self):
        outcome = run_rule(Lay003, "if a; then\n  :\nfi\n")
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

    def test_multi_line_condition(self):
        outcome = run_rule(Lay003, "if a &&\n  b; then\n  :\nfi\n")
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

    def test_indented(self):
        outcome = run_rule(Lay003, "f() {\n  if a\n  then\n    :\n  fi\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(3, 1)]),
        )


class Lay004Rule(unittest.TestCase):
    """BSH-LAY-004: One command per line."""

    def test_two_commands(self):
        outcome = run_rule(Lay004, "echo a; echo b\n")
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

    def test_trailing_semicolon(self):
        outcome = run_rule(Lay004, "echo a;\n")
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

    def test_then_is_fine(self):
        outcome = run_rule(Lay004, "if a; then\n  b\nfi\n")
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

    def test_body_on_the_then_line(self):
        outcome = run_rule(Lay004, "if a; then b\nfi\n")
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

    def test_one_line_if(self):
        outcome = run_rule(Lay004, "if a; then b; fi\n")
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

    def test_group(self):
        outcome = run_rule(Lay004, "{ a; b; }\n")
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

    def test_background(self):
        outcome = run_rule(Lay004, "a &\nb\n")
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

    def test_case_body(self):
        outcome = run_rule(Lay004, "case x in\n  a)\n    b; c\n    ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(3, 6)]),
        )

    def test_and_list(self):
        outcome = run_rule(Lay004, "a && b\n")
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


class Lay005Rule(unittest.TestCase):
    """Tests for BSH-LAY-005.

    Maximum line length: the threshold `max_line_length`.
    """

    def test_too_long(self):
        outcome = run_rule(Lay005, "echo " + "a" * 120 + "\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 101)]),
        )

    def test_at_the_limit(self):
        outcome = run_rule(Lay005, "x=" + "a" * 98 + "\n")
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

    def test_one_over(self):
        outcome = run_rule(Lay005, "x=" + "a" * 99 + "\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 101)]),
        )

    def test_characters_not_bytes(self):
        outcome = run_rule(Lay005, "echo " + "é" * 100 + "\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 196)]),
        )

    def test_here_document(self):
        outcome = run_rule(Lay005, "cat <<EOF\n" + "a" * 150 + "\nEOF\n")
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

    def test_string_continuation(self):
        outcome = run_rule(Lay005, 'echo "a\n' + "b" * 150 + '"\n')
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


class Lay006Rule(unittest.TestCase):
    """Tests for BSH-LAY-006.

    Maximum function length, from the `name() {` line to the closing
    brace: `max_function_lines`.
    """

    def test_41_lines(self):
        outcome = run_rule(Lay006, "f() {\n" + "  :\n" * 39 + "}\n")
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

    def test_40_lines(self):
        outcome = run_rule(Lay006, "f() {\n" + "  :\n" * 38 + "}\n")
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

    def test_keyword_form(self):
        outcome = run_rule(Lay006, "function f {\n" + "  :\n" * 45 + "}\n")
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

    def test_no_function(self):
        outcome = run_rule(Lay006, "echo a\n")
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


class Lay007Rule(unittest.TestCase):
    """BSH-LAY-007: Maximum block nesting depth: `max_nesting_depth`."""

    def test_four_deep(self):
        outcome = run_rule(
            Lay007,
            "f() {\n  if a; then\n    for i in b; do\n      while "
            "c; do\n        if d; then\n          :\n        fi\n "
            "     done\n    done\n  fi\n}\n",
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(5, 9)]),
        )

    def test_three_deep(self):
        outcome = run_rule(
            Lay007,
            "f() {\n  if a; then\n    for i in b; do\n      while "
            "c; do\n        :\n      done\n    done\n  fi\n}\n",
        )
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

    def test_elif_is_the_same_level(self):
        outcome = run_rule(
            Lay007,
            "if a; then\n  :\nelif b; then\n  if c; then\n    if "
            "d; then\n      :\n    fi\n  fi\nfi\n",
        )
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

    def test_case_counts_once(self):
        outcome = run_rule(
            Lay007,
            "if a; then\n  if b; then\n    case x in\n      y)\n  "
            "      if c; then\n          :\n        fi\n        "
            ";;\n    esac\n  fi\nfi\n",
        )
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(5, 9)]),
        )

    def test_no_blocks(self):
        outcome = run_rule(Lay007, "echo a\n")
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


class Lay008Rule(unittest.TestCase):
    """BSH-LAY-008: Maximum `&&`/`||` list length: `max_list_chain`."""

    def test_four(self):
        outcome = run_rule(Lay008, "a && b && c && d\n")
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

    def test_three(self):
        outcome = run_rule(Lay008, "a && b && c\n")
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

    def test_mixed(self):
        outcome = run_rule(Lay008, "a && b || c && d\n")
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

    def test_pipelines_count_as_one(self):
        outcome = run_rule(Lay008, "a | b && c | d && e && f\n")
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

    def test_none(self):
        outcome = run_rule(Lay008, "echo a\n")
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


class Lay009Rule(unittest.TestCase):
    """BSH-LAY-009: Maximum pipeline stages: `max_pipeline_stages`."""

    def test_five(self):
        outcome = run_rule(Lay009, "a | b | c | d | e\n")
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

    def test_four(self):
        outcome = run_rule(Lay009, "a | b | c | d\n")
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

    def test_negated(self):
        outcome = run_rule(Lay009, "! a | b | c | d | e\n")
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

    def test_none(self):
        outcome = run_rule(Lay009, "echo a\n")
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


class Lay010Rule(unittest.TestCase):
    """BSH-LAY-010: Maximum file length: `max_file_lines`."""

    def test_401(self):
        outcome = run_rule(Lay010, ":\n" * 401)
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(401, 1)]),
        )

    def test_400(self):
        outcome = run_rule(Lay010, ":\n" * 400)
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
        outcome = run_rule(Lay010, "")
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


class Lay011Rule(unittest.TestCase):
    """Tests for BSH-LAY-011.

    Each `case` pattern is on its own line, its body is indented two
    spaces, and `;;` is on its own line.
    """

    def test_fine(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b\n    ;;\nesac\n")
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

    def test_body_on_the_pattern_line(self):
        outcome = run_rule(Lay011, "case x in\n  a) b\n    ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_terminator_after_the_body(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_all_on_one_line(self):
        outcome = run_rule(Lay011, "case x in\n  a) b ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_empty_branch(self):
        outcome = run_rule(Lay011, "case x in\n  a) ;;\nesac\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(2, 3)]),
        )

    def test_last_branch_without(self):
        outcome = run_rule(Lay011, "case x in\n  a)\n    b\nesac\n")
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

    def test_no_case(self):
        outcome = run_rule(Lay011, "echo a\n")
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
