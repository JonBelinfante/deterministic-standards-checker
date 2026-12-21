# python-kind: test
"""Corpus files for constructs that no rule bans (decisions 013, 014).

Tables are read as paragraphs and the other rules judge their cells.
The two table-of-contents markers are not HTML, and any other spelling
of the comment is.
"""

import unittest

from markdowncheck import catalogue
from tools import make_corpus


TABLE_FINDINGS = {
    "poor/table_bare_url.md": "MKD-BODY-004 5:10",
    "poor/table_no_alt_text.md": "MKD-BODY-003 5:10",
    "poor/table_tab.md": "MKD-FILE-003 5:6",
    "poor/table_trailing_space.md": "MKD-FILE-004 5:20",
}
TABLE_CONFORMING = (
    "good/service-catalogue.md",
    "near-miss/table_cells_that_conform.md",
)


class TheTables(unittest.TestCase):
    """One rule is about tables; the others judge the cells."""

    @classmethod
    def setUpClass(cls):
        entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(entries)

    def test_a_file_of_tables_that_conforms_has_no_finding(self):
        for path in TABLE_CONFORMING:
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [])

    def test_a_fault_inside_a_row_is_found_where_it_is(self):
        for path, finding in TABLE_FINDINGS.items():
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [finding])

    def test_each_file_has_a_table_and_the_fault_is_in_a_row(self):
        for path, finding in TABLE_FINDINGS.items():
            line = int(finding.rsplit(" ", 1)[1].split(":")[0])
            text = make_corpus.CORPUS.joinpath(path).read_text("utf-8")
            with self.subTest(path=path):
                self.assertTrue(text.splitlines()[line - 1].startswith("|"))
                self.assertIn("| --- |", text)

    def test_only_the_table_rules_are_about_tables(self):
        about = []
        for rule in catalogue.Catalogue.load().rules:
            words = rule.text.lower()
            for phrase in ("table of contents", "table of rules"):
                words = words.replace(phrase, "")
            if "table" in words:
                about.append(rule.id)
        self.assertEqual(
            about, ["MKD-BODY-005", "MKD-BODY-006", "MKD-BODY-007"]
        )


TOC_CONFORMING = (
    "good/guide-with-contents.md",
    "good/rules-reference.md",
    "near-miss/rules_markers_that_conform.md",
    "near-miss/toc_markers_that_conform.md",
)


class TheTocMarkers(unittest.TestCase):
    """The two markers are not HTML; any other spelling is."""

    @classmethod
    def setUpClass(cls):
        entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(entries)

    def test_files_with_the_two_markers_have_no_finding(self):
        for path in TOC_CONFORMING:
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [])

    def test_each_marker_spelt_another_way_is_a_finding(self):
        found = self.record["poor/toc_marker_changed.md"]["findings"]
        self.assertEqual(
            found, ["MKD-DIALECT-003 3:1", "MKD-DIALECT-003 8:1"]
        )

    def test_a_rules_marker_in_lower_case_is_a_finding(self):
        found = self.record["poor/rules_marker_lower_case.md"]["findings"]
        self.assertEqual(
            found, ["MKD-DIALECT-003 5:1", "MKD-DIALECT-003 11:1"]
        )


FRONT_CONFORMING = (
    "good/post-with-front-matter.md",
    "near-miss/rules_that_are_not_front_matter.md",
)


class TheFrontMatter(unittest.TestCase):
    """Front matter is no heading and no block (decision 015)."""

    @classmethod
    def setUpClass(cls):
        entries = make_corpus.read_intent(make_corpus.INTENT)
        cls.record = make_corpus.build(entries)

    def test_front_matter_and_look_alike_rules_have_no_finding(self):
        for path in FRONT_CONFORMING:
            with self.subTest(path=path):
                self.assertEqual(self.record[path]["findings"], [])

    def test_settings_after_the_title_are_a_setext_heading(self):
        found = self.record["poor/front_matter_after_title.md"]["findings"]
        self.assertEqual(found, ["MKD-DIALECT-001 4:1"])
