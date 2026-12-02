# python-kind: test
"""The rule tables of the standard come from the catalogue.

They are in docs/compose-standard.md and are written from
composecheck/data/rules.json, so the document cannot drift from the
rules the checker enforces (PRD AC5).
"""

from __future__ import annotations

import os
import re
import unittest

from composecheck.catalogue import ID_PREFIX, Catalogue
from tools import standard_docs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def standard() -> str:
    with open(
        os.path.join(ROOT, "docs", "compose-standard.md"), encoding="utf-8"
    ) as f:
        return f.read()


class TheStandardDocument(unittest.TestCase):
    def test_the_tables_are_exactly_what_the_rule_data_generates(self):
        document = standard()
        self.assertEqual(
            standard_docs.render(document, Catalogue.load()), document
        )

    def test_every_rule_of_the_catalogue_appears_in_a_table(self):
        document = standard()
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertIn(
                    "| " + rule.id.replace(ID_PREFIX, "") + " |", document
                )

    def test_the_quick_reference_names_only_rules_that_exist(self):
        document = standard()
        quick = document.split(
            "## What every compose file must do"
        )[1].split("## Definitions")[0]
        for short_id in sorted(set(re.findall(r"\b[A-Z]+-\d{3}\b", quick))):
            with self.subTest(rule=short_id):
                self.assertTrue(Catalogue.load().has(ID_PREFIX + short_id))

    def test_a_marker_without_rules_or_a_table_without_a_marker_is_refused(self):
        catalogue = Catalogue.load()
        with self.assertRaises(ValueError):
            standard_docs.render(
                "<!-- rules:begin NOPE -->\n<!-- rules:end NOPE -->", catalogue
            )
        with self.assertRaises(ValueError):
            standard_docs.render("no markers at all", catalogue)


class TheCatalogue(unittest.TestCase):
    def test_the_packed_catalogue_loads_and_is_the_file_in_the_repository(self):
        self.assertEqual(
            Catalogue.load().sha256,
            Catalogue.load(
                os.path.join(ROOT, "composecheck", "data", "rules.json")
            ).sha256
        )

    def test_rule_numbers_in_each_family_have_no_gaps(self):
        numbers = {}
        for rule in Catalogue.load().rules:
            numbers.setdefault(rule.family, []).append(
                int(rule.id.rsplit("-", 1)[1])
            )
        for family, found in numbers.items():
            with self.subTest(family=family):
                self.assertEqual(sorted(found), list(range(1, len(found) + 1)))
