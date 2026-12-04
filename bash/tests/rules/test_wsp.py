# python-kind: test
"""Tests for WSP-001 (bashcheck/rules/wsp.py)."""
import unittest

from bashcheck.config import Thresholds
from bashcheck.rules.wsp import Wsp001, Wsp002, Wsp004
from bashcheck.rules.wsp_breaks import Wsp003, Wsp007
from bashcheck.rules.wsp_gaps import Wsp005, Wsp006
from bashcheck.sources import SourceFile
from tests.helpers import run_rule, where


class Wsp001TrailingWhitespace(unittest.TestCase):
    def test_clean_lines_pass(self):
        outcome = run_rule(Wsp001, "echo a\n\necho b\n")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, [])

    def test_trailing_space_and_tab_are_reported_after_the_last_character(
        self,
    ):
        self.assertEqual(
            where(Wsp001, "echo a \necho b\t\n"), [(1, 7), (2, 7)]
        )

    def test_a_blank_line_with_spaces(self):
        finding = run_rule(Wsp001, "echo a\n   \necho b\n").findings[0]
        self.assertEqual((finding.line, finding.column), (2, 1))
        self.assertEqual(
            finding.detail,
            "the line has only whitespace; blank lines must be empty",
        )

    def test_the_detail_counts_the_characters(self):
        self.assertEqual(
            run_rule(Wsp001, "echo a \n").findings[0].detail,
            "the line ends with 1 whitespace character",
        )
        self.assertEqual(
            run_rule(Wsp001, "echo a  \t\n").findings[0].detail,
            "the line ends with 3 whitespace characters",
        )

    def test_whitespace_inside_a_multi_line_string_is_data(self):
        self.assertEqual(where(Wsp001, 'echo "a  \n  b  "\n'), [])

    def test_trailing_whitespace_after_a_closing_quote_is_not_data(self):
        """Check trailing whitespace after a closing quote is not data.

        Check that whitespace at the end of the line that closes a
        string is not data.
        """
        self.assertEqual(where(Wsp001, 'echo "a\nb" \n'), [(2, 3)])

    def test_here_document_body_is_data(self):
        self.assertEqual(
            where(Wsp001, "cat <<EOF\nbody  \n  indented  \nEOF\n"), []
        )

    def test_a_delimiter_with_trailing_space_is_not_a_delimiter(self):
        # so the here-document never closes, the file does not parse,
        # and every line is checked
        self.assertEqual(
            where(Wsp001, "cat <<EOF\nbody  \nEOF \n"), [(2, 5), (3, 4)]
        )

    def test_the_line_with_the_here_document_operator_is_checked(self):
        self.assertEqual(where(Wsp001, "cat <<EOF \nbody\nEOF\n"), [(1, 10)])

    def test_single_quoted_multi_line_string(self):
        self.assertEqual(where(Wsp001, "echo 'a  \nb'\n"), [])

    def test_it_still_runs_when_the_file_does_not_parse(self):
        outcome = run_rule(Wsp001, "if a; then \n  :\n")  # unclosed if
        self.assertTrue(outcome.applicable)
        self.assertEqual(
            [(finding.line, finding.column) for finding in outcome.findings],
            [(1, 11)],
        )

    def test_every_line_is_checked_when_the_file_does_not_parse(self):
        self.assertEqual(
            where(Wsp001, 'echo "a  \n  b"  \nif\n'), [(1, 8), (2, 5)]
        )

    def test_an_empty_file_has_nothing_to_check(self):
        self.assertFalse(run_rule(Wsp001, "").applicable)

    def test_the_last_line_without_a_newline(self):
        self.assertEqual(where(Wsp001, "echo a  "), [(1, 7)])

    def test_crlf_files_are_judged_on_their_text(self):
        outcome = Wsp001().check(
            SourceFile("t.sh", b"echo a \r\necho b\r\n"), Thresholds()
        )
        self.assertEqual(
            [(finding.line, finding.column) for finding in outcome.findings],
            [(1, 7)],
        )

    def test_column_counts_bytes(self):
        self.assertEqual(where(Wsp001, "echo é \n"), [(1, 8)])


class Wsp002Rule(unittest.TestCase):
    """Tests for BSH-WSP-002.

    No blank line directly after an opener (`{`, `then`, `do`, `else`,
    `(`) or directly before a closer (`}`, `fi`, `done`, `esac`, `)`).
    """

    def test_blank_after(self):
        outcome = run_rule(Wsp002, "f() {\n\n  :\n}\n")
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

    def test_blank_before(self):
        outcome = run_rule(Wsp002, "f() {\n  :\n\n}\n")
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

    def test_blank_after_then(self):
        outcome = run_rule(Wsp002, "if a; then\n\n  :\nfi\n")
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

    def test_blank_after_do(self):
        outcome = run_rule(Wsp002, "while a; do\n\n  :\ndone\n")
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

    def test_blank_after_else(self):
        outcome = run_rule(Wsp002, "if a; then\n  :\nelse\n\n  :\nfi\n")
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

    def test_blank_before_esac(self):
        outcome = run_rule(Wsp002, "case x in\n  a)\n    :\n    ;;\n\nesac\n")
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

    def test_two_blanks(self):
        outcome = run_rule(Wsp002, "echo a\n\n\necho b\n")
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

    def test_starts_blank(self):
        outcome = run_rule(Wsp002, "\necho a\n")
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

    def test_ends_blank(self):
        outcome = run_rule(Wsp002, "echo a\n\n")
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

    def test_one_blank_is_fine(self):
        outcome = run_rule(Wsp002, "echo a\n\necho b\n")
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

    def test_blank_in_string(self):
        outcome = run_rule(Wsp002, 'echo "a\n\nb"\n')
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

    def test_blank_in_heredoc(self):
        outcome = run_rule(Wsp002, "cat <<EOF\na\n\nb\nEOF\n")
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

    def test_blank_with_spaces(self):
        outcome = run_rule(Wsp002, "echo a\n   \necho b\n")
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

    def test_empty_file(self):
        outcome = run_rule(Wsp002, "")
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


class Wsp003Rule(unittest.TestCase):
    """Tests for BSH-WSP-003.

    No run of two or more spaces between tokens, apart from indentation.
    """

    def test_extra_space(self):
        outcome = run_rule(Wsp003, "echo a  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_padding(self):
        outcome = run_rule(Wsp003, "echo   a\n")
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

    def test_single_spaces(self):
        outcome = run_rule(Wsp003, "echo a b\n")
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

    def test_tab(self):
        outcome = run_rule(Wsp003, "echo a\tb\n")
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

    def test_before_comment_is_004_s(self):
        outcome = run_rule(Wsp003, "echo a  # c\n")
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

    def test_in_string(self):
        outcome = run_rule(Wsp003, 'echo "a  b"\n')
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

    def test_around_pipe_is_006_s(self):
        outcome = run_rule(Wsp003, "a  |  b\n")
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

    def test_before_a_redirection_is_not_this_rules(self):
        outcome = run_rule(Wsp003, "echo a  >f\n")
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

    def test_indentation_is_not_a_run(self):
        outcome = run_rule(Wsp003, "f() {\n    echo a\n}\n")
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

    def test_after_continuation(self):
        outcome = run_rule(Wsp003, "echo a \\\n    b\n")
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

    def test_in_command_substitution(self):
        outcome = run_rule(Wsp003, "x=$(echo a  b)\n")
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

    def test_in_array_is_007_s(self):
        outcome = run_rule(Wsp003, "a=(1  2)\n")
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


class Wsp004Rule(unittest.TestCase):
    """Tests for BSH-WSP-004.

    An inline comment has exactly one space before `#`, and `#` is
    followed by exactly one space (except `#!` on the first line).
    """

    def test_two_spaces_before(self):
        outcome = run_rule(Wsp004, "echo a   # note\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_no_space_before(self):
        outcome = run_rule(Wsp004, "echo a;# c\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_no_space_after(self):
        outcome = run_rule(Wsp004, "#note\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_two_spaces_after(self):
        outcome = run_rule(Wsp004, "#  note\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_fine(self):
        outcome = run_rule(Wsp004, "echo a # c\n# c\n")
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

    def test_shebang(self):
        outcome = run_rule(Wsp004, "#!/usr/bin/env bash\n")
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

    def test_bare_hash(self):
        # a bare `#` is fine
        outcome = run_rule(Wsp004, "#\n")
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

    def test_hash_in_a_word(self):
        outcome = run_rule(Wsp004, "echo a#b\n")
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

    def test_hash_in_a_string(self):
        outcome = run_rule(Wsp004, 'echo "# c"\n')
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

    def test_no_comments(self):
        outcome = run_rule(Wsp004, "echo a\n")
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


class Wsp005Rule(unittest.TestCase):
    """Tests for BSH-WSP-005.

    One space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`.
    """

    def test_(self):
        outcome = run_rule(Wsp005, "((x + 1))\n")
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

    def test_command_substitution(self):
        outcome = run_rule(Wsp005, "x=$( echo a )\n")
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

    def test_two_spaces(self):
        outcome = run_rule(Wsp005, "[[  -z x ]]\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 4)]),
        )

    def test_none(self):
        # `[[x]]` is a command, not a test: there is no space after `[[`
        outcome = run_rule(Wsp005, "[[x]]\n")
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

    def test_function_head(self):
        outcome = run_rule(Wsp005, "f () {\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_function_brace(self):
        outcome = run_rule(Wsp005, "f(){\n  :\n}\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 4)]),
        )

    def test_correct_forms(self):
        outcome = run_rule(
            Wsp005, "[[ -z x ]]\n(( x + 1 ))\nx=$(echo a)\nf() {\n  :\n}\n"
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

    def test_arithmetic_expansion(self):
        outcome = run_rule(Wsp005, "echo $((x))\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 9)]),
        )

    def test_group(self):
        outcome = run_rule(Wsp005, "{ a;}\n")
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

    def test_one_line_subshell(self):
        outcome = run_rule(Wsp005, "( a )\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_subshell_starting_with(self):
        outcome = run_rule(Wsp005, "x=$( (a) )\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 9)]),
        )

    def test_multi_line(self):
        outcome = run_rule(Wsp005, "x=$(\n  echo a\n)\n")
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


class Wsp006Rule(unittest.TestCase):
    """Tests for BSH-WSP-006.

    One space either side of `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`.
    """

    def test_pipe(self):
        outcome = run_rule(Wsp006, "a|b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_redirect(self):
        outcome = run_rule(Wsp006, "echo a>f\n")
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

    def test_heredoc_delimiter(self):
        outcome = run_rule(Wsp006, "cat << 'EOF'\nx\nEOF\n")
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

    def test_correct(self):
        outcome = run_rule(
            Wsp006, "a | b\necho a > f\ncat <<'EOF'\nx\nEOF\na 2>&1\n"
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

    def test_fd_form_spaced(self):
        # the file does not parse, so there is nothing for the rule to
        # look at
        outcome = run_rule(Wsp006, "a 2> &1\n")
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

    def test_here_string(self):
        outcome = run_rule(Wsp006, "cat <<<x\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_and_list(self):
        outcome = run_rule(Wsp006, "a&&b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 2)]),
        )

    def test_case_pattern_bar_is_008_s(self):
        outcome = run_rule(Wsp006, "case x in\n  a|b)\n    :\n    ;;\nesac\n")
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

    def test_arithmetic_comparison(self):
        outcome = run_rule(Wsp006, "(( $#> 0 ))\n")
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

    def test_inside_a_string(self):
        outcome = run_rule(Wsp006, 'echo "a|b"\n')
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

    def test_end_of_line(self):
        outcome = run_rule(Wsp006, "a |\n  b\n")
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


class Wsp007Rule(unittest.TestCase):
    """Tests for BSH-WSP-007.

    A line-continuation backslash has one space before it and nothing
    after it.
    """

    def test_none_before(self):
        outcome = run_rule(Wsp007, "echo a\\\n  b\n")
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

    def test_two_before(self):
        outcome = run_rule(Wsp007, "echo a  \\\n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 9)]),
        )

    def test_space_after(self):
        outcome = run_rule(Wsp007, "echo a \\ \n  b\n")
        self.assertEqual(
            (
                outcome.applicable,
                [
                    (finding.line, finding.column)
                    for finding in outcome.findings
                ],
            ),
            (True, [(1, 8)]),
        )

    def test_fine(self):
        outcome = run_rule(Wsp007, "echo a \\\n  b\n")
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

    def test_escaped_backslash(self):
        outcome = run_rule(Wsp007, "echo a \\\\\n")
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

    def test_in_comment(self):
        outcome = run_rule(Wsp007, "# a \\\necho a\n")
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

    def test_in_string(self):
        outcome = run_rule(Wsp007, 'echo "a \\\nb"\n')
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
