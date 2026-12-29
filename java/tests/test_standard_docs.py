# python-kind: test
"""Writing the tables of the standard from the catalogue (T0-3)."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from javacheck import catalogue
from tools import standard_docs

DOCS = Path(__file__).resolve().parent.parent / "docs"
STANDARD = DOCS / "java-standard.md"
APPROVED = DOCS / "rules-approved.json"
HEADER = (
    "| ID | Rule | Why | How to fix | Principle | Profiles |\n"
    "| --- | --- | --- | --- | --- | --- |\n"
)
DOCUMENT = (
    "Intro.\n\n<!-- rules:begin DOC -->\n"
    + HEADER
    + "| DOC-001 | Text with a \\| bar. | Why. | Fix. | P1, P2 | A, L |\n"
    + "| DOC-002 | Second. | Why two. | Fix two. | P3 | all |\n"
    + "<!-- rules:end DOC -->\n\nMiddle.\n\n<!-- rules:begin CMT -->\n"
    + HEADER
    + "| CMT-001 | Comment. | Why. | Fix. | P1 | T |\n"
    + "<!-- rules:end CMT -->\nEnd.\n"
)


def _rule(short: str, text: str, profiles: list[str]) -> dict[str, object]:
    family = short.split("-")[0]
    return {
        "id": f"JAV-{short}",
        "family": family,
        "stage": 2,
        "principles": ["P1"],
        "text": text,
        "why": "Why.",
        "fix": "Fix.",
        "profiles": profiles,
    }


def _catalogue(rules: list[dict[str, object]]) -> catalogue.Catalogue:
    return catalogue.Catalogue(
        {
            "standard": {"name": "Java standard", "version": 1},
            "constitutionVersion": 1,
            "principles": [
                {"id": f"P{number}", "name": f"Principle {number}"}
                for number in range(1, 4)
            ],
            "rules": rules,
        }
    )


class TheStandard(unittest.TestCase):
    def test_the_approved_rows_are_written_back_unchanged(self):
        data = json.loads(APPROVED.read_text(encoding="utf-8"))
        self.assertEqual(len(data["rules"]), 135)
        document = STANDARD.read_text(encoding="utf-8")
        after = standard_docs.render(document, catalogue.Catalogue(data))
        self.assertEqual(after, document)


class TheRows(unittest.TestCase):
    def test_all_three_profiles_are_written_as_all(self):
        self.assertEqual(standard_docs.profiles_text(("A", "L", "T")), "all")
        self.assertEqual(standard_docs.profiles_text(("A", "L")), "A, L")
        self.assertEqual(standard_docs.profiles_text(("T",)), "T")

    def test_a_bar_in_a_cell_is_escaped(self):
        self.assertEqual(standard_docs.escape("a|b"), "a\\|b")

    def test_a_rule_written_from_the_data_is_the_row_of_the_document(self):
        first = catalogue.RuleInfo(
            "JAV-DOC-001",
            "DOC",
            2,
            ("P1", "P2"),
            "Text with a | bar.",
            "Why.",
            "Fix.",
            ("A", "L"),
        )
        second = catalogue.RuleInfo(
            "JAV-DOC-002",
            "DOC",
            2,
            ("P3",),
            "Second.",
            "Why two.",
            "Fix two.",
            ("A", "L", "T"),
        )
        lines = DOCUMENT.split("\n")
        self.assertEqual(standard_docs.row(first), lines[5])
        self.assertEqual(standard_docs.row(second), lines[6])


class TheTables(unittest.TestCase):
    def test_a_family_built_in_parts_keeps_its_whole_table(self):
        data = _catalogue([_rule("DOC-002", "Second.", ["A", "L", "T"])])
        changed = DOCUMENT.replace(
            "Second. | Why two. | Fix two. | P3", "Second. | Why. | Fix. | P1"
        )
        self.assertEqual(standard_docs.render(DOCUMENT, data), changed)

    def test_a_rule_the_table_does_not_have_is_added_at_the_end(self):
        data = _catalogue([_rule("DOC-003", "Third.", ["T"])])
        after = standard_docs.render(DOCUMENT, data)
        self.assertIn(
            "| DOC-003 | Third. | Why. | Fix. | P1 | T |\n"
            "<!-- rules:end DOC -->",
            after,
        )

    def test_a_table_with_no_rules_in_the_data_is_kept(self):
        self.assertEqual(
            standard_docs.render(DOCUMENT, _catalogue([])), DOCUMENT
        )

    def test_a_family_with_rules_and_no_table_is_refused(self):
        data = _catalogue([_rule("ZZZ-001", "Z.", ["A"])])
        with self.assertRaises(ValueError):
            standard_docs.render(DOCUMENT, data)

    def test_a_wrong_marker_is_refused(self):
        data = _catalogue([])
        cases = {
            "end first": "<!-- rules:end DOC -->\n",
            "unclosed": "<!-- rules:begin DOC -->\n" + HEADER,
            "repeated": DOCUMENT + DOCUMENT,
            "nested": "<!-- rules:begin DOC -->\n<!-- rules:begin CMT -->\n",
            "other end": "<!-- rules:begin DOC -->\n<!-- rules:end CMT -->\n",
        }
        for name, document in cases.items():
            with self.subTest(case=name), self.assertRaises(ValueError):
                standard_docs.render(document, data)


class TheCommand(unittest.TestCase):
    def _run(self, text: str, *flags: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "standard.md"
            path.write_text(text, encoding="utf-8")
            data = _catalogue([_rule("DOC-003", "Third.", ["T"])])
            argv = ["standard_docs", *flags, str(path)]
            err = io.StringIO()
            with (
                mock.patch("sys.argv", argv),
                mock.patch.object(
                    catalogue.Catalogue, "load", return_value=data
                ),
                contextlib.redirect_stderr(err),
            ):
                code = standard_docs.main()
            return code, path.read_text(encoding="utf-8") + err.getvalue()

    def test_a_document_that_is_right_is_left_alone(self):
        data = _catalogue([_rule("DOC-003", "Third.", ["T"])])
        right = standard_docs.render(DOCUMENT, data)
        self.assertEqual(self._run(right), (0, right))

    def test_the_document_is_written(self):
        code, text = self._run(DOCUMENT)
        self.assertEqual(code, 0)
        self.assertIn("| DOC-003 |", text)

    def test_check_reports_and_does_not_write(self):
        code, text = self._run(DOCUMENT, "--check")
        self.assertEqual(code, 1)
        self.assertNotIn("| DOC-003 |", text)
        self.assertIn("would change", text)

    def test_a_document_that_is_not_valid_gives_2(self):
        code, text = self._run("<!-- rules:end X -->\n")
        self.assertEqual(code, 2)
        self.assertIn("standard_docs:", text)

    def test_a_document_that_is_missing_gives_2(self):
        argv = ["standard_docs", "/nonexistent.md"]
        silent = contextlib.redirect_stderr(io.StringIO())
        with mock.patch("sys.argv", argv), silent:
            self.assertEqual(standard_docs.main(), 2)
