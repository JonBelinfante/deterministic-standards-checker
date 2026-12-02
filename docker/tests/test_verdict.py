# python-kind: test
"""The verdict (P2-5; PRD AC9 to AC11).

Text and JSON, the header, and the wording.
"""
import json
import unittest

from dockerfilecheck import verdict
from dockerfilecheck.orchestrator import FileResult, Report
from tests.fakes import catalogue, entry


def report(rule="DKF-TEST-001", line=2, column=1, detail="a bad thing"):
    return Report(
        rule=rule,
        stage=1,
        principles=("P1", "P2"),
        line=line,
        column=column,
        detail=detail,
        reason="Why it matters.",
        fix="Do this instead.",
    )


class TheVerdict(unittest.TestCase):
    def setUp(self):
        self.cat = catalogue(entry("DKF-TEST-001"), entry("DKF-TEST-002"))
        self.clean = FileResult(
            "a.Dockerfile", "linux", applied=["DKF-TEST-001", "DKF-TEST-002"]
        )
        self.broken = FileResult(
            "b.Dockerfile",
            "windows",
            applied=["DKF-TEST-001"],
            not_applicable=["DKF-TEST-002"],
            reports=[report()],
        )

    def build(self, *files):
        return verdict.build(
            self.cat,
            list(files),
            rules_checked=2,
            checker_version="9.9.9",
            inputs=["a.Dockerfile", "b.Dockerfile"],
        )

    def test_text_output_is_exact(self):
        text = verdict.render_text(self.build(self.clean, self.broken))
        self.assertEqual(text, (
            "b.Dockerfile:2:1  DKF-TEST-001  (P1, P2)\n"
            "  Found: a bad thing\n"
            "  Why: Why it matters.\n"
            "  Fix: Do this instead.\n"
            "a.Dockerfile: conforms to the Test standard, version 1\n"
            "b.Dockerfile: does not conform to the Test standard, version 1\n"
            "dockerfilecheck 9.9.9; constitution 1; 2 of 2 rules checked\n"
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
            "checker": "dockerfilecheck",
            "checkerVersion": "9.9.9",
            "constitutionVersion": 1,
            "standard": "Test standard",
            "standardVersion": 1,
            "rulesInStandard": 2,
            "rulesChecked": 2,
            "inputs": ["a.Dockerfile", "b.Dockerfile"],
        })
        self.assertEqual(data["result"], "does-not-conform")
        clean, broken = data["files"]
        self.assertEqual(
            (clean["result"], clean["target"]), ("conforms", "linux")
        )
        self.assertEqual(
            (broken["target"], broken["rulesNotApplicable"]),
            ("windows", ["DKF-TEST-002"]),
        )
        [finding] = broken["findings"]
        self.assertEqual(
            finding,
            {
                "rule": "DKF-TEST-001",
                "principles": ["P1", "P2"],
                "location": {"line": 2, "column": 1},
                "detail": "a bad thing",
                "reason": "Why it matters.",
                "fix": "Do this instead.",
                "result": "fail",
            },
        )

    def test_there_is_no_nested_location_and_one_version_in_the_header(self):
        data = json.loads(verdict.render_json(self.build(self.broken)))
        self.assertNotIn("nested", json.dumps(data))
        self.assertEqual(
            [k for k in data["header"] if "ersion" in k],
            ["checkerVersion", "constitutionVersion", "standardVersion"],
        )

    def test_the_result_is_conforming_only_when_every_file_conforms(self):
        self.assertTrue(self.build(self.clean).conforms)
        self.assertFalse(self.build(self.clean, self.broken).conforms)

    def test_the_output_is_the_same_twice(self):
        built = self.build(self.clean, self.broken)
        self.assertEqual(
            verdict.render_json(built), verdict.render_json(built)
        )


if __name__ == "__main__":
    unittest.main()
