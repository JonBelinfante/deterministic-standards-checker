# python-kind: test
"""Tests for WSP-001, WSP-002 and WSP-004 (bashcheck/rules/wsp.py)."""

import unittest

from bashcheck.config import Thresholds
from bashcheck.rules.wsp import Wsp001, Wsp002, Wsp004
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


class Wsp001WholeFiles(unittest.TestCase):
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
