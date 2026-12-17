# python-kind: test
"""The catalogue reads the approved rows, and no rule has a profile.

There is one kind of Markdown file (Markdown decision 002).
"""

import copy
import json
from pathlib import Path
import tempfile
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


class TheValuesOfARule(unittest.TestCase):
    def test_an_identifier_listed_twice_is_refused(self):
        data = _approved()
        data["rules"] = [data["rules"][0], data["rules"][0]]
        with self.assertRaisesRegex(catalogue.CatalogueError, "appears twice"):
            catalogue.Catalogue(data)

    def test_an_identifier_outside_its_family_is_refused(self):
        with self.assertRaisesRegex(
            catalogue.CatalogueError, "does not match its family 'OTHER'"
        ):
            catalogue.Catalogue(_with_first("family", "OTHER"))

    def test_a_stage_outside_the_four_is_refused(self):
        for stage in (0, 5):
            with (
                self.subTest(stage=stage),
                self.assertRaisesRegex(
                    catalogue.CatalogueError, f"stage {stage} is not one of"
                ),
            ):
                catalogue.Catalogue(_with_first("stage", stage))

    def test_the_first_and_the_last_stage_are_accepted(self):
        for stage in (1, 4):
            with self.subTest(stage=stage):
                read = catalogue.Catalogue(_with_first("stage", stage))
                self.assertEqual(read.rules[0].stage, stage)

    def test_an_unknown_principle_is_refused(self):
        with self.assertRaisesRegex(
            catalogue.CatalogueError, "cites unknown principle P99"
        ):
            catalogue.Catalogue(_with_first("principles", ["P99"]))

    def test_an_empty_or_blank_text_reason_or_fix_is_refused(self):
        for key in ("text", "why", "fix"):
            for value in ("", "  "):
                with (
                    self.subTest(key=key, value=value),
                    self.assertRaisesRegex(
                        catalogue.CatalogueError, f"has no {key}$"
                    ),
                ):
                    catalogue.Catalogue(_with_first(key, value))


class TheFileOfTheRules(unittest.TestCase):
    def _load(self, raw: bytes) -> catalogue.Catalogue:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.json"
            path.write_bytes(raw)
            return catalogue.Catalogue.load(path)

    def test_a_named_file_is_read_and_hashed(self):
        read = self._load(APPROVED.read_bytes())
        self.assertEqual(
            [rule.id for rule in read.rules],
            [row["id"] for row in _approved()["rules"]],
        )
        self.assertRegex(read.sha256, "^[0-9a-f]{64}$")

    def test_a_file_that_is_not_json_is_refused(self):
        with self.assertRaisesRegex(catalogue.CatalogueError, "is not JSON"):
            self._load(b"{")

    def test_an_empty_file_is_refused(self):
        with self.assertRaisesRegex(catalogue.CatalogueError, "is not JSON"):
            self._load(b"")

    def test_a_file_that_is_not_utf_8_is_refused(self):
        with self.assertRaisesRegex(catalogue.CatalogueError, "is not JSON"):
            self._load(b"\xff")


class FindingARule(unittest.TestCase):
    def test_the_full_and_the_short_identifier_give_the_same_rule(self):
        read = catalogue.Catalogue(_approved())
        full = read.rules[0].id
        short = full.removeprefix(catalogue.ID_PREFIX)
        self.assertNotEqual(short, full)
        self.assertIs(read.rule(full), read.rules[0])
        self.assertIs(read.rule(short), read.rules[0])

    def test_an_unknown_identifier_is_a_key_error(self):
        read = catalogue.Catalogue(_approved())
        for rule_id in ("MKD-FAKE-999", "FAKE-999", ""):
            with self.subTest(rule=rule_id), self.assertRaises(KeyError):
                read.rule(rule_id)
