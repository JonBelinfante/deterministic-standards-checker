# python-kind: test
"""The verdict, as text and as JSON (C-6)."""

import json
import unittest

from javacheck import catalogue, config, verdict, version

RULE = {
    "id": "JAV-DOC-001",
    "family": "DOC",
    "stage": 3,
    "principles": ["P2", "P3"],
    "text": "t",
    "why": "w",
    "fix": "f",
    "profiles": ["A", "L", "T"],
}
DATA = catalogue.Catalogue(
    {
        "standard": {"name": "Java standard", "version": 1},
        "constitutionVersion": 1,
        "principles": [
            {"id": "P2", "name": "Two"},
            {"id": "P3", "name": "Three"},
        ],
        "rules": [RULE, {**RULE, "id": "JAV-DOC-002"}],
    }
)
REPORT = verdict.Report(
    "JAV-DOC-001",
    ("P2", "P3"),
    12,
    5,
    "public function `parse` has no " "docstring",
    "A public name is used by others.",
    "Add a docstring.",
)
FAILING = verdict.FileResult(
    "src/A.java", "library", (REPORT,), ("JAV-DOC-001",), ("JAV-DOC-002",)
)
PASSING = verdict.FileResult("B.java", None, (), ("JAV-DOC-001",), ())
THRESHOLDS = (
    "thresholds: max_class_fields 10, max_class_methods 15, "
    "max_file_lines 500"
)


def _made(*results) -> verdict.Verdict:
    paths = tuple(result.path for result in results)
    return verdict.build(DATA, tuple(results), 2, paths)


class TheHeader(unittest.TestCase):
    def test_it_names_the_checker_the_standard_and_the_counts(self):
        header = _made(PASSING).header
        self.assertEqual(
            header,
            {
                "checker": "javacheck",
                "checkerVersion": version.__version__,
                "constitutionVersion": 1,
                "standard": "Java standard",
                "standardVersion": 1,
                "rulesInStandard": 2,
                "rulesChecked": 2,
                "thresholds": {
                    "max_class_fields": 10,
                    "max_class_methods": 15,
                    "max_file_lines": 500,
                },
                "inputs": ["B.java"],
            },
        )


class TheText(unittest.TestCase):
    def test_a_conforming_run(self):
        self.assertEqual(
            verdict.render_text(_made(PASSING)),
            "B.java (no kind): conforms to the Java standard, version 1\n"
            f"javacheck {version.__version__}; constitution 1; "
            "2 of 2 rules checked\n"
            f"{THRESHOLDS}\n",
        )

    def test_a_failing_run_says_where_what_why_and_how(self):
        self.assertEqual(
            verdict.render_text(_made(FAILING, PASSING)),
            "src/A.java:12:5  JAV-DOC-001  (P2, P3)\n"
            "  Found: public function `parse` has no docstring\n"
            "  Why: A public name is used by others.\n"
            "  Fix: Add a docstring.\n"
            "src/A.java (library): does not conform to the Java standard, "
            "version 1\n"
            "B.java (no kind): conforms to the Java standard, version 1\n"
            f"javacheck {version.__version__}; constitution 1; "
            "2 of 2 rules checked\n"
            f"{THRESHOLDS}\n",
        )

    def test_the_words_never_say_that_a_file_is_good(self):
        text = verdict.render_text(_made(FAILING, PASSING)).lower()
        self.assertNotIn("good", text)
        self.assertNotIn("passed", text)

    def test_the_text_does_not_change_between_runs(self):
        first = verdict.render_text(_made(FAILING, PASSING))
        self.assertEqual(first, verdict.render_text(_made(FAILING, PASSING)))


class TheThresholds(unittest.TestCase):
    def test_the_limits_in_force_are_in_the_header_in_a_fixed_order(self):
        limits = config.Thresholds(3, 4, 5)
        found = verdict.build(DATA, (PASSING,), 2, ("B.java",), limits)
        self.assertEqual(
            list(found.header["thresholds"].items()),
            [
                ("max_class_fields", 3),
                ("max_class_methods", 4),
                ("max_file_lines", 5),
            ],
        )

    def test_the_text_names_them(self):
        limits = config.Thresholds(3, 4, 5)
        found = verdict.build(DATA, (PASSING,), 2, ("B.java",), limits)
        self.assertTrue(
            verdict.render_text(found).endswith(
                "thresholds: max_class_fields 3, max_class_methods 4, "
                "max_file_lines 5\n"
            )
        )

    def test_the_json_names_them(self):
        data = json.loads(verdict.render_json(_made(PASSING)))
        self.assertEqual(
            data["header"]["thresholds"],
            {
                "max_class_fields": 10,
                "max_class_methods": 15,
                "max_file_lines": 500,
            },
        )

    def test_a_header_with_no_limits_prints_an_empty_line_of_them(self):
        self.assertEqual(
            verdict.thresholds_line({"thresholds": None}), "thresholds: "
        )


class TheJson(unittest.TestCase):
    def test_the_shape(self):
        data = json.loads(verdict.render_json(_made(FAILING, PASSING)))
        self.assertEqual(list(data), ["header", "files", "result"])
        self.assertEqual(data["result"], "does-not-conform")
        first, second = data["files"]
        self.assertEqual(
            first,
            {
                "path": "src/A.java",
                "kind": "library",
                "result": "does-not-conform",
                "rulesApplied": ["JAV-DOC-001"],
                "rulesNotApplicable": ["JAV-DOC-002"],
                "findings": [
                    {
                        "rule": "JAV-DOC-001",
                        "principles": ["P2", "P3"],
                        "location": {"line": 12, "column": 5},
                        "detail": REPORT.detail,
                        "reason": REPORT.reason,
                        "fix": REPORT.fix,
                        "result": "fail",
                    }
                ],
            },
        )
        self.assertEqual(second["kind"], None)
        self.assertEqual(second["result"], "conforms")
        self.assertEqual(second["findings"], [])

    def test_a_conforming_run(self):
        data = json.loads(verdict.render_json(_made(PASSING)))
        self.assertEqual(data["result"], "conforms")

    def test_the_output_is_indented_ends_in_a_newline_and_keeps_unicode(self):
        found = verdict.Report("JAV-DOC-001", ("P2",), 1, 1, "café", "r", "f")
        result = verdict.FileResult("é.py", "test", (found,), (), ())
        text = verdict.render_json(_made(result))
        self.assertIn("\n  ", text)
        self.assertTrue(text.endswith("}\n"))
        self.assertIn("café", text)
        self.assertIn("é.py", text)

    def test_the_json_does_not_change_between_runs(self):
        first = verdict.render_json(_made(FAILING, PASSING))
        self.assertEqual(first, verdict.render_json(_made(FAILING, PASSING)))


class TheConforming(unittest.TestCase):
    def test_a_file_conforms_when_it_has_no_report(self):
        self.assertTrue(PASSING.conforms)
        self.assertFalse(FAILING.conforms)

    def test_a_run_conforms_when_every_file_does(self):
        self.assertTrue(_made(PASSING).conforms)
        self.assertTrue(_made().conforms)
        self.assertFalse(_made(PASSING, FAILING).conforms)
