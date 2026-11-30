# python-kind: test
"""The verdict, as text and as JSON (C-6)."""

import json
import unittest

from pythoncheck import catalogue, verdict, version

RULE = {
    "id": "PYT-DOC-001", "family": "DOC", "stage": 3,
    "principles": ["P2", "P3"], "text": "t", "why": "w", "fix": "f",
    "profiles": ["S", "L", "T"],
}
DATA = catalogue.Catalogue({
    "standard": {"name": "Python standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P2", "name": "Two"}, {"id": "P3", "name": "Three"}],
    "rules": [RULE, {**RULE, "id": "PYT-DOC-002"}],
})
REPORT = verdict.Report(
    "PYT-DOC-001", ("P2", "P3"), 12, 5, "public function `parse` has no "
    "docstring", "A public name is used by others.", "Add a docstring.",
)
FAILING = verdict.FileResult(
    "src/a.py", "library", (REPORT,), ("PYT-DOC-001",), ("PYT-DOC-002",)
)
PASSING = verdict.FileResult("b.py", None, (), ("PYT-DOC-001",), ())


def made(*results) -> verdict.Verdict:
    paths = tuple(r.path for r in results)
    return verdict.build(DATA, tuple(results), 2, paths)


class TheHeader(unittest.TestCase):
    def test_it_names_the_checker_the_standard_and_the_counts(self):
        header = made(PASSING).header
        self.assertEqual(
            header,
            {"checker": "pythoncheck", "checkerVersion": version.__version__,
             "constitutionVersion": 1, "standard": "Python standard",
             "standardVersion": 1, "rulesInStandard": 2, "rulesChecked": 2,
             "inputs": ["b.py"]},
        )


class TheText(unittest.TestCase):
    def test_a_conforming_run(self):
        self.assertEqual(
            verdict.render_text(made(PASSING)),
            "b.py: conforms to the Python standard, version 1\n"
            f"pythoncheck {version.__version__}; constitution 1; "
            "2 of 2 rules checked\n",
        )

    def test_a_failing_run_says_where_what_why_and_how(self):
        self.assertEqual(
            verdict.render_text(made(FAILING, PASSING)),
            "src/a.py:12:5  PYT-DOC-001  (P2, P3)\n"
            "  Found: public function `parse` has no docstring\n"
            "  Why: A public name is used by others.\n"
            "  Fix: Add a docstring.\n"
            "src/a.py: does not conform to the Python standard, version 1\n"
            "b.py: conforms to the Python standard, version 1\n"
            f"pythoncheck {version.__version__}; constitution 1; "
            "2 of 2 rules checked\n",
        )

    def test_the_words_never_say_that_a_file_is_good(self):
        text = verdict.render_text(made(FAILING, PASSING)).lower()
        self.assertNotIn("good", text)
        self.assertNotIn("passed", text)

    def test_the_text_does_not_change_between_runs(self):
        first = verdict.render_text(made(FAILING, PASSING))
        self.assertEqual(first, verdict.render_text(made(FAILING, PASSING)))


class TheJson(unittest.TestCase):
    def test_the_shape(self):
        data = json.loads(verdict.render_json(made(FAILING, PASSING)))
        self.assertEqual(list(data), ["header", "files", "result"])
        self.assertEqual(data["result"], "does-not-conform")
        first, second = data["files"]
        self.assertEqual(
            first,
            {"path": "src/a.py", "profile": "library",
             "result": "does-not-conform",
             "rulesApplied": ["PYT-DOC-001"],
             "rulesNotApplicable": ["PYT-DOC-002"],
             "findings": [{
                 "rule": "PYT-DOC-001", "principles": ["P2", "P3"],
                 "location": {"line": 12, "column": 5},
                 "detail": REPORT.detail, "reason": REPORT.reason,
                 "fix": REPORT.fix, "result": "fail"}]},
        )
        self.assertEqual(second["profile"], None)
        self.assertEqual(second["result"], "conforms")
        self.assertEqual(second["findings"], [])

    def test_a_conforming_run(self):
        data = json.loads(verdict.render_json(made(PASSING)))
        self.assertEqual(data["result"], "conforms")

    def test_the_output_is_indented_ends_in_a_newline_and_keeps_unicode(self):
        found = verdict.Report("PYT-DOC-001", ("P2",), 1, 1, "café",
                               "r", "f")
        result = verdict.FileResult("é.py", "test", (found,), (), ())
        text = verdict.render_json(made(result))
        self.assertIn("\n  ", text)
        self.assertTrue(text.endswith("}\n"))
        self.assertIn("café", text)
        self.assertIn("é.py", text)

    def test_the_json_does_not_change_between_runs(self):
        first = verdict.render_json(made(FAILING, PASSING))
        self.assertEqual(first, verdict.render_json(made(FAILING, PASSING)))


class TheConforming(unittest.TestCase):
    def test_a_file_conforms_when_it_has_no_report(self):
        self.assertTrue(PASSING.conforms)
        self.assertFalse(FAILING.conforms)

    def test_a_run_conforms_when_every_file_does(self):
        self.assertTrue(made(PASSING).conforms)
        self.assertTrue(made().conforms)
        self.assertFalse(made(PASSING, FAILING).conforms)


if __name__ == "__main__":
    unittest.main()
