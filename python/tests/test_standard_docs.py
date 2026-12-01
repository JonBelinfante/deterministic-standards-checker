# python-kind: test
"""Importing a family and writing the tables back (C-2).

The two tools are a pair. What `import_family` reads from the standard,
`standard_docs` writes back byte for byte.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from pythoncheck import catalogue
from tools import import_family, standard_docs

STANDARD = Path(import_family.STANDARD)
HEADER = (
    "| ID | Rule | Why | How to fix | Principle | Profiles |\n"
    "|---|---|---|---|---|---|\n"
)
DOCUMENT = (
    "Intro.\n\n<!-- rules:begin DOC -->\n" + HEADER
    + "| DOC-001 | Text with a \\| bar. | Why. | Fix. | P1, P2 | S, L |\n"
    + "| DOC-002 | Second. | Why two. | Fix two. | P3 | all |\n"
    + "<!-- rules:end DOC -->\n\nMiddle.\n\n<!-- rules:begin CMT -->\n"
    + HEADER
    + "| CMT-001 | Comment. | Why. | Fix. | P1 | T |\n"
    + "<!-- rules:end CMT -->\nEnd.\n"
)
EMPTY = {
    "standard": {"name": "Python standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": f"P{number}", "name": f"Principle {number}"}
                   for number in range(1, 9)],
    "rules": [],
}


def _full_catalogue(
    document: str, families: list[object]
) -> catalogue.Catalogue:
    merged = import_family.merge(EMPTY, document, families)
    return catalogue.Catalogue(merged)


class TheImport(unittest.TestCase):
    def test_a_row_is_read_with_its_cells_split_and_unescaped(self):
        rules = import_family.rows_of(DOCUMENT, "DOC")
        self.assertEqual(
            rules[0],
            {"id": "PYT-DOC-001", "family": "DOC", "stage": 3,
             "principles": ["P1", "P2"], "text": "Text with a | bar.",
             "why": "Why.", "fix": "Fix.", "profiles": ["S", "L"]},
        )
        self.assertEqual(rules[1]["profiles"], ["S", "L", "T"])

    def test_the_stage_of_each_family(self):
        cases = {
            "LAY-001": 1, "LAY-004": 1, "STRUCT-001": 1, "STRUCT-002": 1,
            "STRUCT-009": 1, "LAY-005": 2, "HDR-001": 2, "CMT-001": 2,
            "NAME-009": 2, "STRUCT-003": 3, "IMP-001": 3, "NAME-001": 3,
            "TYPE-001": 3, "DOC-001": 3, "CLS-001": 3, "DATA-001": 3,
            "FUNC-001": 4, "FLOW-001": 4, "IDIOM-001": 4, "NUM-001": 4,
            "RE-001": 4, "ERR-001": 4, "LOG-001": 4, "DYN-001": 4,
            "IO-001": 4, "SEC-001": 4, "SCOPE-001": 4, "PERF-001": 4,
            "TEST-001": 4,
        }
        for short, stage in cases.items():
            with self.subTest(rule=short):
                self.assertEqual(import_family.stage_of(short), stage)

    def test_a_family_with_no_table_is_refused(self):
        with self.assertRaises(ValueError):
            import_family.rows_of(DOCUMENT, "NOPE")

    def test_a_row_that_is_not_a_rule_of_the_family_is_refused(self):
        bad = DOCUMENT.replace("| DOC-002 |", "| CMT-002 |")
        with self.assertRaises(ValueError):
            import_family.rows_of(bad, "DOC")
        short = DOCUMENT.replace("| P3 | all |", "| P3 |")
        with self.assertRaises(ValueError):
            import_family.rows_of(short, "DOC")

    def test_the_rules_are_in_the_order_of_the_document(self):
        data = import_family.merge(EMPTY, DOCUMENT, ["CMT", "DOC"])
        self.assertEqual([raw["id"] for raw in data["rules"]],
                         ["PYT-DOC-001", "PYT-DOC-002", "PYT-CMT-001"])

    def test_a_family_that_is_imported_again_is_replaced(self):
        once = import_family.merge(EMPTY, DOCUMENT, ["DOC", "CMT"])
        changed = DOCUMENT.replace("Second.", "Second, changed.")
        twice = import_family.merge(once, changed, ["DOC"])
        self.assertEqual(len(twice["rules"]), 3)
        self.assertEqual(twice["rules"][1]["text"], "Second, changed.")

    def test_the_order_of_the_families_is_that_of_the_document(self):
        self.assertEqual(import_family.family_order(DOCUMENT), ["DOC", "CMT"])

    def test_the_data_is_written_in_one_layout(self):
        data = import_family.merge(EMPTY, DOCUMENT, ["DOC"])
        text = import_family.dump(data)
        self.assertEqual(json.loads(text), data)
        self.assertEqual(import_family.dump(json.loads(text)), text)
        self.assertEqual(text.count("\n    {\"id\": \"PYT-DOC-"), 2)
        self.assertTrue(text.endswith("}\n"))
        self.assertEqual(import_family.dump(EMPTY).count('"rules": []'), 1)


class ThePartsOfAFamily(unittest.TestCase):
    def test_one_rule_can_be_imported_by_its_identifier(self):
        data = import_family.merge(EMPTY, DOCUMENT, ["DOC-002"])
        self.assertEqual([raw["id"] for raw in data["rules"]], ["PYT-DOC-002"])

    def test_a_rule_and_a_family_can_be_imported_together(self):
        data = import_family.merge(EMPTY, DOCUMENT, ["DOC-002", "CMT"])
        self.assertEqual([raw["id"] for raw in data["rules"]],
                         ["PYT-DOC-002", "PYT-CMT-001"])

    def test_a_rule_is_added_to_the_ones_already_there(self):
        first = import_family.merge(EMPTY, DOCUMENT, ["DOC-002"])
        both = import_family.merge(first, DOCUMENT, ["DOC-001"])
        self.assertEqual([raw["id"] for raw in both["rules"]],
                         ["PYT-DOC-001", "PYT-DOC-002"])

    def test_a_family_built_in_parts_keeps_its_whole_table(self):
        data = _full_catalogue(DOCUMENT, ["DOC-002"])
        self.assertEqual(standard_docs.render(DOCUMENT, data), DOCUMENT)

    def test_a_built_rule_is_written_from_the_data_and_the_rest_is_kept(self):
        data = _full_catalogue(DOCUMENT.replace("Why two.", "Because."),
                              ["DOC-002"])
        after = standard_docs.render(DOCUMENT, data)
        self.assertEqual(after, DOCUMENT.replace("Why two.", "Because."))
        self.assertIn("Text with a \\| bar.", after)

    def test_a_rule_the_table_does_not_have_is_added_at_the_end(self):
        data = _full_catalogue(DOCUMENT, ["DOC"])
        shorter = DOCUMENT.replace(
            "| DOC-002 | Second. | Why two. | Fix two. | P3 | all |\n", "")
        after = standard_docs.render(shorter, data)
        self.assertEqual(after, DOCUMENT)


class TheTables(unittest.TestCase):
    def test_what_is_imported_is_written_back_unchanged(self):
        data = _full_catalogue(DOCUMENT, ["DOC", "CMT"])
        self.assertEqual(standard_docs.render(DOCUMENT, data), DOCUMENT)

    def test_a_changed_rule_changes_its_table_only(self):
        data = _full_catalogue(DOCUMENT.replace("Why two.", "Because."),
                              ["DOC", "CMT"])
        after = standard_docs.render(DOCUMENT, data)
        self.assertEqual(after, DOCUMENT.replace("Why two.", "Because."))

    def test_a_table_with_no_rules_in_the_data_is_kept(self):
        data = _full_catalogue(DOCUMENT, ["DOC"])
        self.assertEqual(standard_docs.render(DOCUMENT, data), DOCUMENT)

    def test_a_bar_is_escaped(self):
        data = _full_catalogue(DOCUMENT, ["DOC"])
        self.assertIn("Text with a \\| bar.",
                      standard_docs.render(DOCUMENT, data))

    def test_a_family_with_rules_and_no_table_is_refused(self):
        data = _full_catalogue(DOCUMENT, ["DOC", "CMT"])
        with self.assertRaises(ValueError):
            standard_docs.render("No tables here.\n", data)

    def test_a_marker_that_is_wrong_is_refused(self):
        data = _full_catalogue(DOCUMENT, ["DOC"])
        cases = {
            "unclosed": "<!-- rules:begin DOC -->\n",
            "a second begin": "<!-- rules:begin DOC -->\n"
                              "<!-- rules:begin CMT -->\n",
            "an end for another": "<!-- rules:begin DOC -->\n"
                                  "<!-- rules:end CMT -->\n",
            "a stray end": "<!-- rules:end DOC -->\n",
            "a table twice": DOCUMENT + DOCUMENT,
        }
        for name, document in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    standard_docs.render(document, data)


class TheStandardItself(unittest.TestCase):
    def test_every_family_of_the_standard_is_read_and_written_back(self):
        document = STANDARD.read_text(encoding="utf-8")
        families = import_family.family_order(document)
        data = _full_catalogue(document, families)
        self.assertEqual(len(families), 23)
        self.assertEqual(len(data.rules), 189)
        self.assertEqual(standard_docs.render(document, data), document)

    def test_every_rule_of_the_standard_has_text_reason_and_fix(self):
        document = STANDARD.read_text(encoding="utf-8")
        families = import_family.family_order(document)
        for rule in _full_catalogue(document, families).rules:
            with self.subTest(rule=rule.id):
                self.assertTrue(rule.text and rule.why and rule.fix)


class TheCommandLines(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.document = self.folder / "standard.md"
        self.document.write_text(DOCUMENT, encoding="utf-8")
        self.rules = self.folder / "rules.json"
        self.rules.write_text(import_family.dump(EMPTY), encoding="utf-8")

    def run_import(self, *families: str) -> int:
        argv = ["import_family", *families]
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("sys.argv", argv))
            stack.enter_context(
                mock.patch.object(import_family, "STANDARD", self.document))
            stack.enter_context(
                mock.patch.object(import_family, "RULES", self.rules))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            return import_family.main()

    def run_docs(self, *arguments: str) -> int:
        argv = ["standard_docs", *arguments]
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("sys.argv", argv))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            stack.enter_context(mock.patch.object(
                catalogue.Catalogue, "load",
                return_value=_full_catalogue(DOCUMENT, ["DOC", "CMT"])))
            return standard_docs.main()

    def test_the_import_writes_the_data(self):
        self.assertEqual(self.run_import("DOC", "CMT"), 0)
        found = catalogue.Catalogue.load(self.rules)
        self.assertEqual(len(found.rules), 3)

    def test_the_import_of_an_unknown_family_is_exit_2(self):
        self.assertEqual(self.run_import("NOPE"), 2)
        self.assertEqual(
            json.loads(self.rules.read_text(encoding="utf-8"))["rules"], []
        )

    def test_the_import_of_a_missing_document_is_exit_2(self):
        self.document.unlink()
        self.assertEqual(self.run_import("DOC"), 2)

    def test_the_docs_are_unchanged_when_they_match(self):
        self.assertEqual(self.run_docs(str(self.document)), 0)
        self.assertEqual(self.document.read_text(encoding="utf-8"), DOCUMENT)

    def test_the_docs_are_written_when_they_differ(self):
        edited = DOCUMENT.replace("Second.", "Edited by hand.")
        self.document.write_text(edited, encoding="utf-8")
        self.assertEqual(self.run_docs(str(self.document)), 0)
        self.assertEqual(self.document.read_text(encoding="utf-8"), DOCUMENT)

    def test_check_does_not_write_and_gives_exit_1(self):
        edited = DOCUMENT.replace("Second.", "Edited by hand.")
        self.document.write_text(edited, encoding="utf-8")
        self.assertEqual(self.run_docs("--check", str(self.document)), 1)
        self.assertEqual(self.document.read_text(encoding="utf-8"), edited)

    def test_check_gives_0_when_they_match(self):
        self.assertEqual(self.run_docs("--check", str(self.document)), 0)

    def test_a_missing_or_wrong_document_is_exit_2(self):
        self.assertEqual(self.run_docs(str(self.folder / "none.md")), 2)
        self.document.write_text("<!-- rules:end DOC -->\n", encoding="utf-8")
        self.assertEqual(self.run_docs(str(self.document)), 2)
