# python-kind: test
"""The rule tables of the standard are written from the rule data (C-2).

The approved rows are read straight from `docs/rules-approved.json`, so
the whole standard is rendered before any family is imported.
"""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from markdowncheck import catalogue
from tools import standard_docs

ROOT = Path(__file__).resolve().parent.parent
STANDARD = ROOT / "docs" / "markdown-standard.md"
APPROVED = ROOT / "docs" / "rules-approved.json"
ENCODING = "utf-8"
RULES = "rules"
RULE_COUNT = 20
DOCUMENT_ARGUMENT = "standard_docs"
CHECK = "--check"

HEADER = (
    "| ID | Rule | Why | How to fix | Principle |\n"
    "| --- | --- | --- | --- | --- |\n"
)
FIRST_ROW = "| FILE-001 | Text with a \\| bar. | Why. | Fix. | P1, P4 |\n"
SECOND_ROW = "| FILE-002 | Second. | Why two. | Fix two. | P3 |\n"
BEGIN_FILE = "<!-- rules:begin FILE -->\n"
END_FILE = "<!-- rules:end FILE -->\n"
FILE_TABLE = BEGIN_FILE + HEADER + FIRST_ROW + SECOND_ROW + END_FILE
BODY_TABLE = (
    "<!-- rules:begin BODY -->\n" + HEADER
    + "| BODY-001 | Not built. | Why. | Fix. | P2 |\n"
    + "<!-- rules:end BODY -->\n"
)
DOCUMENT = "Intro.\n\n" + FILE_TABLE + "\nMiddle.\n\n" + BODY_TABLE + "End.\n"
FIRST = {
    "id": "MKD-FILE-001", "family": "FILE", "stage": 1,
    "principles": ["P1", "P4"], "text": "Text with a | bar.",
    "why": "Why.", "fix": "Fix.",
}
SECOND = {
    "id": "MKD-FILE-002", "family": "FILE", "stage": 1,
    "principles": ["P3"], "text": "Second.", "why": "Why two.",
    "fix": "Fix two.",
}


def _approved() -> dict[str, object]:
    return json.loads(APPROVED.read_text(encoding=ENCODING))


def _catalogue(*rows: dict[str, object]) -> catalogue.Catalogue:
    return catalogue.Catalogue({**_approved(), RULES: list(rows)})


def _without_rows(document: str) -> str:
    # Other tables of the standard have rows that start with a rule, so
    # only the lines between a pair of markers are dropped.
    kept = []
    inside = False
    for line in document.split("\n"):
        inside = inside and not line.startswith(standard_docs.END)
        row = inside and line.startswith(("| FILE-", "| DIALECT-", "| HEAD-",
                                          "| BODY-"))
        if not row:
            kept.append(line)
        inside = inside or line.startswith(standard_docs.BEGIN)
    return "\n".join(kept)


class TheApprovedStandard(unittest.TestCase):
    def setUp(self):
        self.document = STANDARD.read_text(encoding=ENCODING)
        self.data = catalogue.Catalogue(_approved())

    def test_every_approved_row_is_loaded(self):
        self.assertEqual(len(self.data.rules), RULE_COUNT)

    def test_the_standard_is_rendered_unchanged(self):
        after = standard_docs.render(self.document, self.data)
        self.assertEqual(after, self.document)

    def test_every_row_is_written_from_the_data_and_none_is_kept(self):
        empty = _without_rows(self.document)
        removed = self.document.count("\n") - empty.count("\n")
        self.assertEqual(removed, RULE_COUNT)
        self.assertEqual(standard_docs.render(empty, self.data), self.document)


class TheRows(unittest.TestCase):
    def test_a_row_has_five_cells_and_its_bars_are_escaped(self):
        rule = _catalogue(FIRST).rules[0]
        self.assertEqual(standard_docs.row(rule) + "\n", FIRST_ROW)

    def test_a_row_that_differs_from_the_data_is_rewritten(self):
        edited = DOCUMENT.replace("Why two.", "Edited by hand.")
        after = standard_docs.render(edited, _catalogue(FIRST, SECOND))
        self.assertEqual(after, DOCUMENT)

    def test_a_table_with_six_columns_is_rewritten_with_five(self):
        wide = DOCUMENT.replace(
            HEADER + FIRST_ROW,
            "| ID | Rule | Why | How to fix | Principle | Profiles |\n"
            "| --- | --- | --- | --- | --- | --- |\n" + FIRST_ROW,
        )
        after = standard_docs.render(wide, _catalogue(FIRST, SECOND))
        self.assertEqual(after, DOCUMENT)

    def test_a_rule_that_is_not_built_keeps_its_row_as_written(self):
        edited = DOCUMENT.replace("Why two.", "Not imported yet.")
        self.assertEqual(
            standard_docs.render(edited, _catalogue(FIRST)), edited)

    def test_a_rule_the_table_does_not_have_is_added_at_the_end(self):
        shorter = DOCUMENT.replace(SECOND_ROW, "")
        after = standard_docs.render(shorter, _catalogue(FIRST, SECOND))
        self.assertEqual(after, DOCUMENT)

    def test_a_family_with_no_rules_keeps_its_table_as_written(self):
        edited = DOCUMENT.replace(HEADER + "| BODY-001", "As\nis\n| BODY-001")
        after = standard_docs.render(edited, _catalogue(FIRST, SECOND))
        self.assertEqual(after, edited)

    def test_no_rules_at_all_change_nothing(self):
        after = standard_docs.render(DOCUMENT, _catalogue())
        self.assertEqual(after, DOCUMENT)


def _assert_refused(
    case: unittest.TestCase, document: str, message: str
) -> None:
    with case.assertRaisesRegex(ValueError, message):
        standard_docs.render(document, _catalogue(FIRST))


class TheMarkers(unittest.TestCase):
    def test_a_family_with_rules_and_no_table(self):
        _assert_refused(self, BODY_TABLE, "families with rules but no table")

    def test_a_table_that_is_never_closed(self):
        unclosed = BEGIN_FILE + HEADER + FIRST_ROW
        _assert_refused(self, unclosed, "is not closed")

    def test_a_table_that_opens_inside_another(self):
        nested = BEGIN_FILE + BODY_TABLE + END_FILE
        _assert_refused(self, nested, "is not closed")

    def test_a_table_that_appears_twice(self):
        _assert_refused(self, FILE_TABLE + FILE_TABLE, "appears twice")

    def test_an_end_marker_outside_a_table(self):
        _assert_refused(self, FILE_TABLE + END_FILE, "unexpected end marker")

    def test_the_end_marker_of_another_table(self):
        _assert_refused(
            self,
            BEGIN_FILE + HEADER + "<!-- rules:end BODY -->\n" + END_FILE,
            "unexpected end marker",
        )


class TheCommand(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "standard.md"
        loaded = mock.patch.object(
            catalogue.Catalogue,
            "load",
            return_value=_catalogue(FIRST, SECOND),
        )
        loaded.start()
        self.addCleanup(loaded.stop)
        self.errors = io.StringIO()

    def run_on(self, document: str, *options: str) -> int:
        self.path.write_text(document, encoding=ENCODING)
        argv = [DOCUMENT_ARGUMENT, *options, str(self.path)]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stderr(self.errors),
        ):
            return standard_docs.main()

    def written(self) -> str:
        return self.path.read_text(encoding=ENCODING)

    def test_a_document_that_is_as_it_should_be(self):
        self.assertEqual(self.run_on(DOCUMENT), 0)
        self.assertEqual(self.written(), DOCUMENT)

    def test_a_document_that_has_drifted_is_written(self):
        self.assertEqual(self.run_on(DOCUMENT.replace(SECOND_ROW, "")), 0)
        self.assertEqual(self.written(), DOCUMENT)

    def test_check_reports_drift_and_writes_nothing(self):
        drifted = DOCUMENT.replace("Why two.", "Edited by hand.")
        self.assertEqual(self.run_on(drifted, CHECK), 1)
        self.assertEqual(self.written(), drifted)
        self.assertIn("would change", self.errors.getvalue())

    def test_check_passes_a_document_that_is_as_it_should_be(self):
        self.assertEqual(self.run_on(DOCUMENT, CHECK), 0)

    def test_a_document_that_is_not_valid(self):
        self.assertEqual(self.run_on(FILE_TABLE + END_FILE), 2)
        self.assertIn("unexpected end marker", self.errors.getvalue())
