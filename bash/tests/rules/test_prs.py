# python-kind: test
"""Tests for PRS-001 and PRS-002 (bashcheck/rules/prs.py)."""
import unittest

from bashcheck.rules.prs import Prs001, Prs002
from tests.helpers import run_rule, where


class Prs001Parses(unittest.TestCase):
    """The file must parse. Unparseable input fails under this rule (definition 1)."""

    def test_a_valid_file_passes(self):
        outcome = run_rule(Prs001, "if true; then\n  :\nfi\n")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, [])

    def test_an_empty_file_and_a_comment_only_file_parse(self):
        self.assertEqual(where(Prs001, ""), [])
        self.assertEqual(where(Prs001, "# only a comment\n"), [])

    def test_an_unclosed_construct_is_reported_where_it_was_opened(self):
        self.assertEqual(where(Prs001, "x=1\nif a; then\n  :\n"), [(2, 1)])
        self.assertEqual(where(Prs001, "f() {\n  :\n"), [(1, 5)])
        self.assertEqual(where(Prs001, 'echo "abc\n'), [(1, 6)])

    def test_a_stray_closer(self):
        self.assertEqual(where(Prs001, "echo a\nfi\n"), [(2, 1)])

    def test_an_empty_body_does_not_parse(self):
        # this is what makes FLO-005's "no empty branch" a parse failure
        self.assertEqual(where(Prs001, "if a; then\nfi\n"), [(1, 7)])
        self.assertEqual(where(Prs001, "while a; do\ndone\n"), [(1, 10)])
        self.assertEqual(where(Prs001, "{\n}\n"), [(1, 1)])

    def test_an_empty_case_branch_is_valid(self):
        self.assertEqual(where(Prs001, "case x in\n  a) ;;\nesac\n"), [])

    def test_a_here_document_that_never_closes_is_reported_at_its_operator(
        self,
    ):
        self.assertEqual(where(Prs001, "x=1\ncat <<EOF\nbody\n"), [(2, 5)])

    def test_an_operator_with_nothing_after_it(self):
        self.assertEqual(where(Prs001, "echo a |\n"), [(1, 8)])
        self.assertEqual(where(Prs001, "echo a >\n"), [(1, 8)])

    def test_invalid_utf8_does_not_parse(self):
        from tests.helpers import source
        from bashcheck.config import Thresholds
        from bashcheck.sources import SourceFile

        outcome = Prs001().check(
            SourceFile("t.sh", b"echo ok\necho \xff\n"), Thresholds()
        )
        self.assertEqual(
            [(finding.line, finding.column) for finding in outcome.findings],
            [(2, 6)],
        )

    def test_the_finding_says_why(self):
        finding = run_rule(Prs001, "echo a\nfi\n").findings[0]
        self.assertTrue(finding.detail.startswith("the file does not parse: "))


class Prs002Encoding(unittest.TestCase):
    """UTF-8, no byte-order mark, LF line endings, and the file ends with a newline."""

    @staticmethod
    def findings_of(raw: bytes):
        from bashcheck.config import Thresholds
        from bashcheck.sources import SourceFile

        outcome = Prs002().check(SourceFile("t.sh", raw), Thresholds())
        return [
            (finding.line, finding.column, finding.detail)
            for finding in outcome.findings
        ]

    def test_a_clean_file_passes(self):
        self.assertEqual(self.findings_of(b"echo a\n"), [])

    def test_always_applicable(self):
        from bashcheck.config import Thresholds
        from bashcheck.sources import SourceFile

        self.assertTrue(
            Prs002().check(SourceFile("t.sh", b""), Thresholds()).applicable
        )

    def test_byte_order_mark(self):
        self.assertEqual(
            self.findings_of(b"\xef\xbb\xbfecho a\n"),
            [(1, 1, "the file starts with a byte-order mark")],
        )

    def test_carriage_returns_are_counted_and_the_first_is_located(self):
        found = self.findings_of(b"echo a\r\necho b\r\n")
        self.assertEqual(found[0][:2], (1, 7))
        self.assertIn("2 carriage returns", found[0][2])
        self.assertIn(
            "1 carriage return;", self.findings_of(b"echo a\r\n")[0][2]
        )

    def test_invalid_utf8_is_located_at_the_bad_byte(self):
        self.assertEqual(
            self.findings_of(b"echo ok\necho \xff\n"),
            [(2, 6, "the file is not valid UTF-8")],
        )

    def test_missing_final_newline_is_reported_at_the_end(self):
        self.assertEqual(
            self.findings_of(b"echo a"),
            [(1, 7, "the file does not end with a newline")],
        )

    def test_empty_file(self):
        self.assertEqual(
            self.findings_of(b""),
            [(1, 1, "the file is empty; it must end with a newline")],
        )

    def test_extra_blank_lines_at_the_end_are_another_rules_business(self):
        self.assertEqual(self.findings_of(b"echo a\n\n\n"), [])

    def test_several_faults_are_all_reported(self):
        self.assertEqual(
            len(self.findings_of(b"\xef\xbb\xbfecho a\r\n\xff")), 4
        )
