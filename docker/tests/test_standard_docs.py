# python-kind: test
"""The rule tables of the standard are written from the rules.

The tables in docs/dockerfile-standard.md come from
dockerfilecheck/data/rules.json, so the document cannot drift from the
rules the checker enforces (PRD AC5). A family not built yet keeps its
hand-written table until its phase.
"""
from pathlib import Path
import re
import sys
import tempfile
from unittest import mock
import unittest

from dockerfilecheck.catalogue import Catalogue, ID_PREFIX
from tools import standard_docs

ROOT = Path(__file__).resolve().parent.parent


def _standard() -> str:
    return (ROOT / "docs" / "dockerfile-standard.md").read_text(
        encoding="utf-8"
    )

TABLE_ROW = re.compile(r"^\| ([A-Z]+-\d{3}) \|", re.M)


class TheStandardDocument(unittest.TestCase):
    def test_the_tables_are_exactly_what_the_rule_data_generates(self):
        document = _standard()
        self.assertEqual(
            standard_docs.render(document, Catalogue.load()), document
        )

    def test_every_rule_of_the_catalogue_appears_in_a_table(self):
        document = _standard()
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertIn(
                    "| " + rule.id.replace(ID_PREFIX, "") + " |", document
                )

    def test_the_quick_reference_names_only_rules_that_exist_in_the_document(
        self
    ):
        document = _standard()
        quick = document.split("## What every Dockerfile must do")[1].split(
            "## Definitions"
        )[0]
        for short_id in sorted(set(re.findall(r"\b[A-Z]+-\d{3}\b", quick))):
            with self.subTest(rule=short_id):
                self.assertIn("| " + short_id + " |", document)

    def test_a_table_that_no_rule_belongs_to_is_refused(self):
        with self.assertRaises(ValueError):
            standard_docs.render(
                "<!-- rules:begin NOPE -->\n<!-- rules:end NOPE -->",
                Catalogue.load(),
            )

    def test_every_rule_is_built_into_a_table_of_the_standard(self):
        """All 52 rules are built, so no table is hand-written.

        All 52 rules are built, so no table is hand-written any more
        (delivery plan, P8-6).
        """
        catalogue = Catalogue.load()
        self.assertEqual(
            standard_docs.render(_standard(), catalogue), _standard()
        )
        self.assertEqual(len(catalogue.rules), 52)

    def test_a_table_that_is_never_closed_is_refused(self):
        with self.assertRaises(ValueError):
            standard_docs.render(
                "<!-- rules:begin NOPE -->\nx", Catalogue.load()
            )

    def test_a_built_table_that_is_never_closed_or_repeated_is_refused(self):
        catalogue = Catalogue.load()
        with self.assertRaises(ValueError):
            standard_docs.render("<!-- rules:begin STRUCT -->\nx", catalogue)
        twice = "<!-- rules:begin STRUCT -->\n<!-- rules:end STRUCT -->\n" * 2
        with self.assertRaises(ValueError):
            standard_docs.render(twice, catalogue)

    def test_an_end_marker_alone_or_a_family_with_no_marker_is_refused(self):
        with self.assertRaises(ValueError):
            standard_docs.render("<!-- rules:end STRUCT -->", Catalogue.load())
        with self.assertRaises(ValueError):
            standard_docs.render("no markers at all", Catalogue.load())

    def run_main(self, *arguments):
        with mock.patch.object(sys, "argv", ["standard_docs", *arguments]):
            return standard_docs.main()

    def test_the_command_checks_and_rewrites(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "standard.md")
            document = _standard()
            stale = document.replace(
                "| STRUCT-006 | No `ONBUILD` instruction.",
                "| STRUCT-006 | Changed.",
            )
            self.assertNotEqual(stale, document)
            with open(path, "w", encoding="utf-8") as f:
                f.write(stale)
            self.assertEqual(self.run_main("--check", path), 1)
            self.assertEqual(self.run_main(path), 0)
            self.assertEqual(self.run_main("--check", path), 0)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), document)


class TheCatalogue(unittest.TestCase):
    def test_the_packed_catalogue_loads_and_is_the_file_in_the_repository(
        self
    ):
        self.assertEqual(
            Catalogue.load().sha256,
            Catalogue.load(
                str(ROOT / "dockerfilecheck" / "data" / "rules.json")
            ).sha256,
        )

    def test_rule_numbers_in_each_family_have_no_gaps(self):
        rules = Catalogue.load().rules
        numbers = {
            family: [
                int(rule.id.rsplit("-", 1)[1])
                for rule in rules
                if rule.family == family
            ]
            for family in {rule.family for rule in rules}
        }
        for family, found in numbers.items():
            with self.subTest(family=family):
                self.assertEqual(sorted(found), list(range(1, len(found) + 1)))

    def test_the_standard_names_the_same_rules_as_each_built_family_table(
        self
    ):
        document = _standard()
        catalogue = Catalogue.load()
        for family in {rule.family for rule in catalogue.rules}:
            table = document.split(f"<!-- rules:begin {family} -->")[1].split(
                f"<!-- rules:end {family} -->"
            )[0]
            listed = {
                name
                for name in TABLE_ROW.findall(table)
                if name.rsplit("-", 1)[0] == family
            }
            with self.subTest(family=family):
                self.assertEqual(
                    listed,
                    {
                        rule_item.id.replace(ID_PREFIX, "")
                        for rule_item in catalogue.rules
                        if rule_item.family == family
                    },
                )
