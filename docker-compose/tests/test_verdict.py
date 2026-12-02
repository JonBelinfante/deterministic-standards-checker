# python-kind: test
"""The verdict (P2-5, P2-6; PRD AC9 to AC11).

It covers text and JSON, the header, and the wording.
"""

from __future__ import annotations

import json
import unittest

from composecheck import verdict
from composecheck.orchestrator import FileResult, Report
from tests.fakes import catalogue, entry


def _report(rule="CMP-TEST-001", line=2, column=1, detail="a bad thing"):
    return Report(
        rule=rule,
        stage=1,
        principles=("P1",),
        line=line,
        column=column,
        detail=detail,
                  reason="Why it matters.", fix="Do this instead.")


class TheVerdict(unittest.TestCase):
    def setUp(self):
        self.cat = catalogue(entry("CMP-TEST-001"), entry("CMP-TEST-002"))
        self.clean = FileResult(
            "a.yaml", "complete", applied=["CMP-TEST-001", "CMP-TEST-002"]
        )
        self.broken = FileResult(
            "b.yaml",
            None,
            applied=["CMP-TEST-001"],
            not_applicable=["CMP-TEST-002"],
                                 reports=[_report()])

    def build(self, *files):
        return verdict.build(
            self.cat, list(files), rules_checked=2, checker_version="9.9.9",
                             inputs=["a.yaml", "b.yaml"], env_files=[".env"])

    def test_text_output_is_exact(self):
        text = verdict.render_text(self.build(self.clean, self.broken))
        self.assertEqual(text, (
            "b.yaml:2:1  CMP-TEST-001  (P1)\n"
            "  Found: a bad thing\n"
            "  Why: Why it matters.\n"
            "  Fix: Do this instead.\n"
            "a.yaml: conforms to the Test standard, version 1\n"
            "b.yaml: does not conform to the Test standard, version 1\n"
            "composecheck 9.9.9; constitution 1; 2 of 2 rules checked\n"
        ))

    def test_wording_never_says_the_file_is_good(self):
        text = verdict.render_text(self.build(self.clean))
        self.assertIn("conforms to the Test standard, version 1", text)
        self.assertNotIn("good", text.lower())

    def test_json_header_and_files(self):
        data = json.loads(
            verdict.render_json(self.build(self.clean, self.broken))
        )
        self.assertEqual(data["header"], {
            "checker": "composecheck",
            "checkerVersion": "9.9.9",
            "constitutionVersion": 1,
            "standard": "Test standard",
            "standardVersion": 1,
            "rulesInStandard": 2,
            "rulesChecked": 2,
            "inputs": ["a.yaml", "b.yaml"],
            "envFiles": [".env"],
        })
        self.assertEqual(data["result"], "does-not-conform")
        clean, broken = data["files"]
        self.assertEqual(clean["result"], "conforms")
        self.assertEqual(broken["rulesNotApplicable"], ["CMP-TEST-002"])
        [finding] = broken["findings"]
        self.assertEqual(finding, {
            "rule": "CMP-TEST-001",
            "principles": ["P1"],
            "location": {"line": 2, "column": 1},
            "detail": "a bad thing",
            "reason": "Why it matters.",
            "fix": "Do this instead.",
            "result": "fail",
        })

    def test_json_is_byte_identical_on_repeat(self):
        first = verdict.render_json(self.build(self.clean, self.broken))
        second = verdict.render_json(self.build(self.clean, self.broken))
        self.assertEqual(first, second)
        self.assertTrue(first.endswith("\n"))

    def test_a_file_with_no_findings_conforms_and_the_run_conforms(self):
        self.assertTrue(self.build(self.clean).conforms)
        self.assertFalse(self.build(self.clean, self.broken).conforms)
