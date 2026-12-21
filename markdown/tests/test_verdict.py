# python-kind: test
"""The verdict, as text and as JSON (C-6, design section 6)."""

import json
import unittest

from markdowncheck import catalogue, verdict, version

RULE = {
    "id": "MKD-FAKE-001", "family": "FAKE", "stage": 3,
    "principles": ["P2", "P3"], "text": "t", "why": "w", "fix": "f",
}
DATA = catalogue.Catalogue({
    "standard": {"name": "Markdown standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P2", "name": "Two"}, {"id": "P3", "name": "Three"}],
    "rules": [RULE, {**RULE, "id": "MKD-FAKE-002"}],
})
REPORT = verdict.Report(
    "MKD-FAKE-001", ("P2", "P3"), 12, 5, "a bare URL",
    "A reader cannot tell where it ends.", "Write it as a link.",
)
FAILING = verdict.FileResult(
    "docs/a.md", (REPORT,), ("MKD-FAKE-001",), ("MKD-FAKE-002",)
)
PASSING = verdict.FileResult("b.md", (), ("MKD-FAKE-001",), ())
LAST_LINE = (
    f"markdowncheck {version.__version__}; constitution 1; "
    "2 of 2 rules checked\n"
)


def _made(*results: verdict.FileResult) -> verdict.Verdict:
    paths = tuple(result.path for result in results)
    return verdict.build(DATA, results, 2, paths)


class TheHeader(unittest.TestCase):
    def test_it_names_the_checker_the_standard_and_the_counts(self):
        header = _made(PASSING).header
        self.assertEqual(
            header,
            {"checker": "markdowncheck", "checkerVersion": version.__version__,
             "constitutionVersion": 1, "standard": "Markdown standard",
             "standardVersion": 1, "rulesInStandard": 2, "rulesChecked": 2,
             "inputs": ["b.md"]},
        )

    def test_its_keys_are_in_one_order(self):
        self.assertEqual(
            list(_made(PASSING).header),
            ["checker", "checkerVersion", "constitutionVersion", "standard",
             "standardVersion", "rulesInStandard", "rulesChecked", "inputs"],
        )


class TheWording(unittest.TestCase):
    def test_a_file_with_no_finding_conforms(self):
        self.assertEqual(
            verdict.wording(PASSING, _made(PASSING).header),
            "b.md: conforms to the Markdown standard, version 1",
        )

    def test_a_file_with_a_finding_does_not(self):
        self.assertEqual(
            verdict.wording(FAILING, _made(FAILING).header),
            "docs/a.md: does not conform to the Markdown standard, version 1",
        )

    def test_the_packaged_catalogue_gives_the_same_words(self):
        made = verdict.build(
            catalogue.Catalogue.load(), (PASSING,), 0, ("b.md",)
        )
        self.assertIn(
            "b.md: conforms to the Markdown standard, version 9\n",
            verdict.render_text(made),
        )

    def test_the_words_never_say_that_a_file_is_good(self):
        made = _made(FAILING, PASSING)
        for text in (verdict.render_text(made), verdict.render_json(made)):
            for word in ("good", "passed", "correct"):
                with self.subTest(word=word):
                    self.assertNotIn(word, text)


class TheText(unittest.TestCase):
    def test_a_conforming_run(self):
        self.assertEqual(
            verdict.render_text(_made(PASSING)),
            "b.md: conforms to the Markdown standard, version 1\n" + LAST_LINE,
        )

    def test_a_failing_run_says_where_what_why_and_how(self):
        self.assertEqual(
            verdict.render_text(_made(FAILING, PASSING)),
            "docs/a.md:12:5  MKD-FAKE-001  (P2, P3)\n"
            "  Found: a bare URL\n"
            "  Why: A reader cannot tell where it ends.\n"
            "  Fix: Write it as a link.\n"
            "docs/a.md: does not conform to the Markdown standard, version 1\n"
            "b.md: conforms to the Markdown standard, version 1\n"
            + LAST_LINE,
        )

    def test_no_files_give_the_last_line_alone(self):
        self.assertEqual(verdict.render_text(_made()), LAST_LINE)


class TheJson(unittest.TestCase):
    def test_the_whole_shape(self):
        data = json.loads(verdict.render_json(_made(FAILING, PASSING)))
        self.assertEqual(list(data), ["header", "files", "result"])
        self.assertEqual(data["result"], "does-not-conform")
        self.assertEqual(data["files"], [
            {"path": "docs/a.md",
             "result": "does-not-conform",
             "rulesApplied": ["MKD-FAKE-001"],
             "rulesNotApplicable": ["MKD-FAKE-002"],
             "findings": [{
                 "rule": "MKD-FAKE-001", "principles": ["P2", "P3"],
                 "location": {"line": 12, "column": 5},
                 "detail": "a bare URL", "reason": REPORT.reason,
                 "fix": REPORT.fix, "result": "fail"}]},
            {"path": "b.md", "result": "conforms",
             "rulesApplied": ["MKD-FAKE-001"], "rulesNotApplicable": [],
             "findings": []},
        ])

    def test_the_keys_of_a_file_and_of_a_finding_are_in_one_order(self):
        data = json.loads(verdict.render_json(_made(FAILING)))
        (file,) = data["files"]
        self.assertEqual(
            list(file),
            ["path", "result", "rulesApplied", "rulesNotApplicable",
             "findings"],
        )
        self.assertEqual(
            list(file["findings"][0]),
            ["rule", "principles", "location", "detail", "reason", "fix",
             "result"],
        )

    def test_a_run_in_which_every_file_conforms(self):
        data = json.loads(verdict.render_json(_made(PASSING)))
        self.assertEqual(data["result"], "conforms")

    def test_it_ends_with_one_line_feed(self):
        text = verdict.render_json(_made(PASSING))
        self.assertTrue(text.endswith("}\n"))
        self.assertFalse(text.endswith("\n\n"))

    def test_a_path_that_is_not_ascii_is_written_as_it_is(self):
        result = verdict.FileResult("\xe9.md", (), (), ())
        self.assertIn('"\xe9.md"', verdict.render_json(_made(result)))
