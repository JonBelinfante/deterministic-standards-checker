# python-kind: test
"""The STRUCT rules (P3-1 to P3-3).

Where each reports, what it says, when it does not apply, and the
Windows target end to end. The golden samples prove each clause. These
tests prove positions, details and edge cases.
"""
import unittest

from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.registry import RULES
from dockerfilecheck.rules.structure import (
    Struct001,
    Struct002,
    Struct003,
    Struct004,
    Struct005,
    Struct006,
    Struct007,
)
from dockerfilecheck.sources import SourceFile, parsed


def _source(data):
    raw = data if isinstance(data, bytes) else data.encode("utf-8")
    tree, error = parsed(raw)
    return SourceFile("a.Dockerfile", raw, tree, error)


def _found(rule, data):
    outcome = rule().check(_source(data))
    return outcome.applicable, [
        (item.line, item.column, item.detail) for item in outcome.findings
    ]


class TheStruct001(unittest.TestCase):
    def test_an_unknown_instruction_is_reported_without_quoting_it(self):
        applicable, findings = _found(
            Struct001, "FROM a\n  RUM secret-value\n"
        )
        self.assertEqual(
            (applicable, findings), (True, [(2, 3, "an unknown instruction")])
        )

    def test_a_readable_file_applies_and_passes(self):
        self.assertEqual(_found(Struct001, "FROM a\n"), (True, []))

    def test_an_empty_file_parses(self):
        self.assertEqual(_found(Struct001, ""), (True, []))


class TheStruct002(unittest.TestCase):
    def test_each_problem_is_reported_once_at_its_first_place(self):
        data = b"\xef\xbb\xbfFROM a\r\n# caf\xe9\r\nUSER app"
        _, findings = _found(Struct002, data)
        self.assertEqual(findings, [
            (1, 1, "the file starts with a byte-order mark"),
            (2, 6, "the file is not valid UTF-8"),
            (1, 10, "the file uses CRLF line endings"),
            (3, 9, "the file does not end with a newline"),
        ])

    def test_a_clean_file_passes_and_an_empty_file_passes(self):
        self.assertEqual(_found(Struct002, "FROM a\n"), (True, []))
        self.assertEqual(_found(Struct002, b""), (True, []))

    def test_a_lone_carriage_return_is_not_an_lf_ending(self):
        self.assertEqual(
            _found(Struct002, b"FROM a\rUSER x\n")[1][0][2],
            "the file uses CRLF line endings",
        )

    def test_a_file_that_is_not_utf_8_is_still_read_by_the_other_rules(self):
        data = b"FROM a\n# caf\xe9\nUSER app\n"
        self.assertEqual(_found(Struct001, data), (True, []))


class TheStruct003(unittest.TestCase):
    def test_the_first_instruction_is_named_by_keyword_only(self):
        self.assertEqual(
            _found(Struct003, "# c\nENV KEY=hunter2\nFROM a\n"),
            (True, [(2, 1, "the first instruction is ENV, not FROM or ARG")]),
        )

    def test_from_and_arg_pass(self):
        self.assertEqual(_found(Struct003, "FROM a\n"), (True, []))
        self.assertEqual(_found(Struct003, "ARG V=1\nFROM a\n"), (True, []))

    def test_a_file_with_no_instruction_is_not_applicable(self):
        self.assertEqual(_found(Struct003, "# only a comment\n"), (False, []))

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertEqual(_found(Struct003, "RUM x\n"), (False, []))


class TheStruct004(unittest.TestCase):
    def test_each_keyword_not_in_upper_case_is_reported(self):
        self.assertEqual(
            _found(Struct004, "from a\nRun x\nONBUILD run y\n"),
            (
                True,
                [
                    (1, 1, "FROM is not written in upper case"),
                    (2, 1, "RUN is not written in upper case"),
                    (3, 9, "RUN is not written in upper case"),
                ],
            ),
        )

    def test_upper_case_passes_and_a_comment_is_not_an_instruction(self):
        self.assertEqual(_found(Struct004, "# from a\nFROM a\n"), (True, []))

    def test_a_file_with_no_instruction_is_not_applicable(self):
        self.assertEqual(_found(Struct004, "# c\n"), (False, []))


class TheStruct005(unittest.TestCase):
    DIRECTIVE = "# syntax=docker/dockerfile:1\n"

    def test_the_first_use_is_reported_and_names_the_construct(self):
        text = (
            "FROM a\nCOPY --link x y\nRUN --mount=type=cache,target=/c make\n"
        )
        _, findings = _found(Struct005, text)
        self.assertEqual(
            findings,
            [
                (
                    2,
                    6,
                    "COPY --link is BuildKit-only syntax and line 1 is not `# "
                    "syntax=docker/dockerfile:1`",
                )
            ],
        )

    def test_a_here_document_is_reported_at_its_opener(self):
        _, findings = _found(Struct005, "FROM a\nRUN cat <<EOF\nx\nEOF\n")
        self.assertEqual(findings[0][:2], (2, 9))
        self.assertIn("a RUN here-document", findings[0][2])

    def test_a_file_without_buildkit_syntax_is_not_applicable(self):
        self.assertEqual(
            _found(Struct005, "FROM a\nRUN make\nCOPY x y\nADD x.tar /\n"),
            (False, []),
        )

    def test_a_flag_that_every_builder_knows_is_not_buildkit_only(self):
        self.assertEqual(
            _found(
                Struct005,
                "FROM a\nADD --chown=a:b x.tar /\n"
                "COPY --from=b --chown=a:b x y\n",
            ),
            (False, []),
        )

    def test_a_run_flag_other_than_mount_is_not_buildkit_only_here(self):
        self.assertEqual(
            _found(Struct005, "FROM a\nRUN --network=none make\n"), (False, [])
        )

    def test_the_directive_on_line_one_passes(self):
        self.assertEqual(
            _found(
                Struct005,
                self.DIRECTIVE
                + "FROM a\nRUN --mount=type=cache,target=/c make\n",
            ),
            (True, []),
        )

    def test_a_syntax_directive_on_line_two_fails(self):
        text = (
            "# escape=\\\n"
            + self.DIRECTIVE
            + "FROM a\nRUN --mount=type=cache,target=/c make\n"
        )
        self.assertEqual(len(_found(Struct005, text)[1]), 1)

    def test_a_windows_file_is_not_judged_by_it(self):
        catalogue = Catalogue.load()
        self.assertEqual(catalogue.rule("STRUCT-005").targets, "linux")


class TheStruct006(unittest.TestCase):
    def test_each_onbuild_is_reported_at_the_keyword(self):
        self.assertEqual(
            _found(Struct006, "FROM a\nonbuild RUN x\nONBUILD COPY a b\n"),
            (True, [(2, 1, "ONBUILD is used"), (3, 1, "ONBUILD is used")]),
        )

    def test_a_file_without_onbuild_is_not_applicable(self):
        self.assertEqual(_found(Struct006, "FROM a\nRUN x\n"), (False, []))

    def test_the_text_is_never_quoted(self):
        _, findings = _found(Struct006, "FROM a\nONBUILD ENV TOKEN=hunter2\n")
        self.assertNotIn("hunter2", repr(findings))


class TheStruct007(unittest.TestCase):
    def test_a_windows_from_is_reported_at_the_image(self):
        self.assertEqual(
            _found(
                Struct007,
                "FROM --platform=windows/amd64 "
                "mcr.microsoft.com/windows/servercore:ltsc2022\n",
            ),
            (
                True,
                [
                    (
                        1,
                        31,
                        "the file builds a Windows image, which version 1 "
                        "does not judge",
                    )
                ],
            ),
        )

    def test_the_backtick_escape_is_reported_at_the_directive(self):
        self.assertEqual(
            _found(
                Struct007, "# syntax=docker/dockerfile:1\n# escape=`\nFROM a\n"
            )[1][0][:2],
            (2, 1),
        )

    def test_a_linux_file_passes(self):
        self.assertEqual(_found(Struct007, "FROM python:3.12.4\n"), (True, []))

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertEqual(_found(Struct007, "RUM x\n"), (False, []))


class TheWindowsTarget(unittest.TestCase):
    """A Windows file reports STRUCT-007 only.

    A Windows file reports STRUCT-007 only; every Linux rule is not
    applicable (decision 006; P3-3).
    """

    def run_all(self, text):
        orchestrator = Orchestrator(
            Catalogue.load(),
            [rule() for rule in RULES if "-STRUCT-" in rule.rule_id],
            lambda: Deadline(lambda: 0),
        )
        return orchestrator.check([_source(text)])[0]

    def test_a_windows_file_reports_only_struct_007(self):
        result = self.run_all(
            "# syntax=docker/dockerfile:1\n"
            "FROM mcr.microsoft.com/windows/servercore:ltsc2022\n"
            "RUN --mount=type=cache,target=/c x\nONBUILD RUN y\n"
        )
        self.assertEqual(result.target, "windows")
        self.assertEqual(
            {report.rule for report in result.reports}, {"DKF-STRUCT-007"}
        )
        self.assertEqual(
            sorted(result.not_applicable), ["DKF-STRUCT-005", "DKF-STRUCT-006"]
        )

    def test_the_same_file_as_linux_reports_the_linux_rules(self):
        result = self.run_all("FROM python:3.12.4\nONBUILD RUN y\n")
        self.assertEqual(
            {report.rule for report in result.reports}, {"DKF-STRUCT-006"}
        )

    def test_a_file_that_does_not_parse_fails_only_struct_001(self):
        result = self.run_all("FROM a\nRUM x\n")
        self.assertEqual(
            {report.rule for report in result.reports}, {"DKF-STRUCT-001"}
        )
