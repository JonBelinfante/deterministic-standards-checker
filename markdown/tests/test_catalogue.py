# python-kind: test
"""The catalogue reads the approved rows, and no rule has a profile.

There is one kind of Markdown file (Markdown decision 002).
"""

import copy
import json
from pathlib import Path
import unittest

from markdowncheck import catalogue

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"


def _approved() -> dict[str, object]:
    return json.loads(APPROVED.read_text(encoding="utf-8"))


def _with_first(key: str, value: object) -> dict[str, object]:
    data = copy.deepcopy(_approved())
    data["rules"][0][key] = value
    return data


class TheApprovedRows(unittest.TestCase):
    def test_every_approved_row_is_accepted(self):
        data = _approved()
        read = catalogue.Catalogue(data)
        self.assertEqual(
            [rule.id for rule in read.rules],
            [row["id"] for row in data["rules"]],
        )
        self.assertTrue(read.rules)

    def test_each_approved_row_is_accepted_on_its_own(self):
        for row in _approved()["rules"]:
            with self.subTest(rule=row["id"]):
                read = catalogue.Catalogue({**_approved(), "rules": [row]})
                self.assertTrue(read.has(row["id"]))


class TheKeysOfARule(unittest.TestCase):
    def test_a_profiles_key_is_refused(self):
        with self.assertRaisesRegex(catalogue.CatalogueError, "profiles"):
            catalogue.Catalogue(_with_first("profiles", ["S", "L", "T"]))

    def test_an_empty_profiles_key_is_refused(self):
        with self.assertRaisesRegex(catalogue.CatalogueError, "profiles"):
            catalogue.Catalogue(_with_first("profiles", []))

    def test_the_refusal_names_the_rule_and_not_the_value(self):
        with self.assertRaises(catalogue.CatalogueError) as caught:
            catalogue.Catalogue(_with_first("profiles", "a-value"))
        message = str(caught.exception)
        self.assertIn(_approved()["rules"][0]["id"], message)
        self.assertNotIn("a-value", message)

    def test_an_entry_with_no_id_and_another_key_is_refused(self):
        data = _approved()
        data["rules"] = [{"profiles": ["S"]}]
        with self.assertRaisesRegex(catalogue.CatalogueError, "malformed"):
            catalogue.Catalogue(data)

    def test_an_entry_that_is_not_an_object_is_refused(self):
        data = _approved()
        data["rules"] = ["not an object"]
        with self.assertRaisesRegex(catalogue.CatalogueError, "malformed"):
            catalogue.Catalogue(data)

    def test_a_missing_key_is_refused(self):
        data = _approved()
        del data["rules"][0]["why"]
        with self.assertRaisesRegex(catalogue.CatalogueError, "malformed"):
            catalogue.Catalogue(data)
