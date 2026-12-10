# python-kind: test
"""Test bashcheck/verdict.py, the shared contract.

Tests for bashcheck/verdict.py: the shared contract (PRD section 11, AC9
to AC11).

The renderers are checked byte for byte against
testdata/verdict/sample.json and sample.txt.
"""
import json
from pathlib import Path
import unittest

from bashcheck.config import Thresholds
from bashcheck.verdict import (
    FAIL,
    PASS,
    FileVerdict,
    Finding,
    Identity,
    Verdict,
)
from tests.helpers import TESTDATA, read

P2 = {"id": "P2", "name": "Explicit over implicit"}


SAMPLE_IDENTITY = Identity(
    checker="bash-check",
    checker_version="1.0.0",
    standard_name="Bash standard",
    standard_version=2,
    constitution_version=1,
    parser_name="bashcheck.outline",
    parser_version="1",
)


def sample() -> Verdict:
    """Make the verdict held by the sample files.

    Returns:
        The verdict.
    """
    verdict = Verdict(
        identity=SAMPLE_IDENTITY,
        config=Thresholds().as_dict(),
        rules_in_standard=160,
        rules_checked=3,
        files=[
            FileVerdict(
                path="a.sh",
                tier="medium",
                rules_applied=["BSH-QUO-001"],
                rules_not_applicable=["BSH-FLO-004"],
                findings=[
                    Finding(
                        rule="BSH-QUO-001",
                        principles=[P2],
                        line=42,
                        column=14,
                        detail="unquoted expansion <${name}> & more",
                        reason="Unquoted values are split on spaces.",
                        fix="Wrap it in double quotes.",
                    )
                ],
            ),
            FileVerdict(path="b.sh", rules_applied=["BSH-QUO-001"]),
        ],
    )
    verdict.finalise()
    return verdict


class SameAsTheGoChecker(unittest.TestCase):
    def test_json_is_byte_for_byte_the_go_golden_file(self):
        self.assertEqual(
            sample().render_json(),
            read(str(Path(TESTDATA, "verdict", "sample.json"))),
        )

    def test_text_is_byte_for_byte_the_go_golden_file(self):
        self.assertEqual(
            sample().render_text(),
            read(str(Path(TESTDATA, "verdict", "sample.txt"))),
        )


class Contract(unittest.TestCase):
    def test_header_fields_and_their_order(self):  # AC10
        self.assertEqual(
            list(sample().to_dict()),
            [
                "checker",
                "checkerVersion",
                "standard",
                "constitutionVersion",
                "parser",
                "config",
                "rulesInStandard",
                "rulesChecked",
                "inputs",
                "result",
                "summary",
                "files",
            ],
        )

    def test_every_finding_carries_what_the_contract_requires(self):  # AC9
        finding = sample().to_dict()["files"][0]["findings"][0]
        self.assertEqual(
            list(finding),
            [
                "rule",
                "principle",
                "location",
                "detail",
                "reason",
                "fix",
                "result",
            ],
        )
        self.assertEqual(finding["location"], {"line": 42, "column": 14})
        self.assertEqual(finding["result"], "fail")

    def test_a_file_has_no_tier_unless_it_has_one(self):
        files = sample().to_dict()["files"]
        self.assertEqual(files[0]["tier"], "medium")
        self.assertNotIn("tier", files[1])

    def test_results_are_derived_from_the_findings(self):
        verdict = sample()
        self.assertEqual(
            (verdict.result, verdict.files[0].result, verdict.files[1].result),
            (FAIL, FAIL, PASS),
        )
        verdict.files[0].findings = []
        verdict.finalise()
        self.assertEqual(
            (verdict.result, verdict.files[0].result), (PASS, PASS)
        )

    def test_only_pass_or_fail(self):  # F4
        verdict = sample()
        results = {
            verdict.result,
            *(checked.result for checked in verdict.files),
            *(finding.result for finding in verdict.files[0].findings),
        }
        self.assertLessEqual(results, {PASS, FAIL})

    def test_inputs_follow_the_files(self):
        self.assertEqual(sample().inputs, ["a.sh", "b.sh"])

    def test_json_keeps_non_ascii_text_and_ends_with_a_newline(self):
        verdict = sample()
        verdict.files[0].findings[0].detail = "é < & >"
        text = verdict.render_json()
        self.assertIn("é < & >", text)
        self.assertTrue(text.endswith("}\n"))
        self.assertEqual(
            json.loads(text)["files"][0]["findings"][0]["detail"], "é < & >"
        )


class Wording(unittest.TestCase):
    STD = "the Bash standard, version 2."

    def summary(self, total, failed, checked=160):
        verdict = Verdict(
            identity=Identity(
                checker="c",
                checker_version="1",
                standard_name="Bash standard",
                standard_version=2,
                constitution_version=1,
                parser_name="p",
                parser_version="1",
            ),
            config={},
            rules_in_standard=160,
            rules_checked=checked,
        )
        verdict.files = [
            FileVerdict(
                path=f"{index}.sh",
                findings=[object()] if index < failed else [],
            )
            for index in range(total)
        ]
        verdict.finalise()
        return verdict.summary

    # AC11: "conforms to standard X, version Y", never "this script is
    # good"
    def test_summary_sentences(self):
        self.assertEqual(self.summary(1, 0), "1 file conforms to " + self.STD)
        self.assertEqual(
            self.summary(1, 1), "1 file does not conform to " + self.STD
        )
        self.assertEqual(self.summary(3, 0), "3 files conform to " + self.STD)
        self.assertEqual(
            self.summary(3, 1), "1 of 3 files does not conform to " + self.STD
        )
        self.assertEqual(
            self.summary(3, 2), "2 of 3 files do not conform to " + self.STD
        )
        self.assertEqual(
            self.summary(3, 3), "3 of 3 files do not conform to " + self.STD
        )

    def test_it_says_when_only_some_rules_were_checked(self):
        self.assertTrue(
            self.summary(1, 0, checked=12).endswith(
                " Rules checked: 12 of 160."
            )
        )
        self.assertNotIn("Rules checked", self.summary(1, 0, checked=160))

    def test_no_claim_about_correctness(self):
        for total, failed in ((1, 0), (1, 1), (3, 0), (3, 2)):
            text = self.summary(total, failed).lower()
            for word in ("good", "correct", "works", "safe", "bug"):
                self.assertNotIn(word, text)

    def test_text_form_lists_each_finding_with_all_its_parts(self):
        """Check text form lists each finding with all its parts.

        Check that text form lists each finding with rule principle
        location reason and fix.
        """
        text = sample().render_text()
        for part in (
            "a.sh:42:14",
            "BSH-QUO-001",
            "P2 Explicit over implicit",
            "Found:",
            "Why:",
            "Fix:",
        ):
            self.assertIn(part, text)


P1 = {"id": "P1", "name": "Fail predictably"}
P10 = {"id": "P10", "name": "Tenth"}


def _finding(
    rule: str, principles: list[dict[str, str]], line: int
) -> Finding:
    return Finding(rule, principles, line, 1, "found", "why", "fix")


class GroupedByPrinciple(unittest.TestCase):
    """The text groups findings by first principle, P1 first."""

    def render(self) -> tuple[str, Verdict]:
        verdict = sample()
        verdict.files[0].findings = [
            _finding("BSH-A-001", [P2], 1),
            _finding("BSH-B-001", [P10, P1], 2),
            _finding("BSH-C-001", [P1], 3),
            _finding("BSH-D-001", [P2], 4),
        ]
        return verdict.render_text(), verdict

    def test_groups_run_from_p1_with_a_count_and_keep_the_order_inside(self):
        text, _ = self.render()
        order = [
            text.index(word)
            for word in (
                "== a.sh: P1 Fail predictably (1 finding) ==",
                "BSH-C-001",
                "== a.sh: P2 Explicit over implicit (2 findings) ==",
                "BSH-A-001",
                "BSH-D-001",
                "== a.sh: P10 Tenth (1 finding) ==",
                "BSH-B-001",
            )
        ]
        self.assertEqual(order, sorted(order))

    def test_the_json_keeps_the_report_order(self):
        _, verdict = self.render()
        rules = [
            finding["rule"]
            for finding in verdict.to_dict()["files"][0]["findings"]
        ]
        self.assertEqual(
            rules, ["BSH-A-001", "BSH-B-001", "BSH-C-001", "BSH-D-001"]
        )
