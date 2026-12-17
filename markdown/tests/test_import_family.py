# python-kind: test
"""Rows reach `rules.json` from the approved file, unchanged.

Every import here is into a temporary copy. The expected rows come from
`docs/rules-approved.json`, and the rows in the flavour's own
`rules.json` are never written.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import import_family

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"
DATA = ROOT / "markdowncheck" / "data" / "rules.json"
FAMILIES = ("FILE", "DIALECT", "HEAD", "BODY")


def _approved() -> dict[str, object]:
    return json.loads(APPROVED.read_text(encoding="utf-8"))


def _rows_of(family: str) -> list[dict[str, object]]:
    return [row for row in _approved()["rules"] if row["family"] == family]


class _Copy(unittest.TestCase):
    """A temporary `rules.json` with no rules, which the tool writes."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.target = Path(folder.name) / "rules.json"
        empty = {**_approved(), "rules": []}
        self.write(empty)
        patcher = mock.patch.object(import_family, "RULES", self.target)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, data: dict[str, object]) -> None:
        self.target.write_text(import_family.dump(data), encoding="utf-8")

    def rules(self) -> list[dict[str, object]]:
        return json.loads(self.target.read_text(encoding="utf-8"))["rules"]

    def _imported(self, *names: str) -> list[dict[str, object]]:
        self.assertEqual(import_family.main(list(names)), 0)
        return self.rules()

    def _refused(self, *names: str) -> str:
        before = self.target.read_bytes()
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(import_family.main(list(names)), 2)
        self.assertEqual(self.target.read_bytes(), before)
        return errors.getvalue()


class AFamily(_Copy):
    """An import by the name of a family."""

    def _check_family(self, family: str) -> None:
        rows = self._imported(family)
        expected = _rows_of(family)
        self.assertTrue(expected)
        self.assertEqual(rows, expected)
        for row, approved in zip(rows, expected, strict=True):
            self.assertEqual(row["stage"], approved["stage"])
            self.assertEqual(list(row), list(approved))

    def test_file(self):
        self._check_family("FILE")

    def test_dialect(self):
        self._check_family("DIALECT")

    def test_head(self):
        self._check_family("HEAD")

    def test_body(self):
        self._check_family("BODY")

    def test_the_four_families_are_all_there_are(self):
        found = {row["family"] for row in _approved()["rules"]}
        self.assertEqual(found, set(FAMILIES))


class ARule(_Copy):
    """An import by the identifier of a rule."""

    def test_a_short_identifier_selects_one_row(self):
        rows = self._imported("FILE-003")
        self.assertEqual(rows, [_rows_of("FILE")[2]])

    def test_a_full_identifier_selects_one_row(self):
        rows = self._imported("MKD-HEAD-002")
        self.assertEqual(rows, [_rows_of("HEAD")[1]])

    def test_a_family_and_one_of_its_rules_give_the_family_once(self):
        rows = self._imported("BODY", "BODY-002")
        self.assertEqual(rows, _rows_of("BODY"))


class TheOrder(_Copy):
    """The rows are in the order of the approved file."""

    def test_the_order_of_the_names_does_not_matter(self):
        rows = self._imported("BODY", "FILE", "HEAD", "DIALECT")
        self.assertEqual(rows, _approved()["rules"])

    def test_a_later_import_goes_before_an_earlier_one(self):
        self._imported("BODY")
        rows = self._imported("FILE")
        self.assertEqual(rows, _rows_of("FILE") + _rows_of("BODY"))

    def test_a_rule_goes_to_its_place_inside_its_family(self):
        self._imported("FILE-004")
        rows = self._imported("FILE-002")
        family = _rows_of("FILE")
        self.assertEqual(rows, [family[1], family[3]])


class TheData(_Copy):
    """What is written, and what is left as it was."""

    def test_a_second_import_changes_nothing(self):
        self._imported("DIALECT")
        once = self.target.read_bytes()
        self._imported("DIALECT")
        self.assertEqual(self.target.read_bytes(), once)

    def test_a_row_that_differs_is_replaced(self):
        data = _approved()
        data["rules"] = [{**_rows_of("HEAD")[0], "text": "Other words."}]
        self.write(data)
        self.assertEqual(self._imported("HEAD"), _rows_of("HEAD"))

    def test_the_rows_of_other_families_are_kept(self):
        self._imported("HEAD")
        rows = self._imported("BODY")
        self.assertEqual(rows, _rows_of("HEAD") + _rows_of("BODY"))

    def test_every_family_gives_the_bytes_of_the_approved_file(self):
        self._imported(*FAMILIES)
        self.assertEqual(self.target.read_bytes(), APPROVED.read_bytes())

    def test_the_flavours_own_data_is_already_in_the_layout(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertEqual(
            import_family.dump(data).encode("utf-8"), DATA.read_bytes()
        )


class WhatIsRefused(_Copy):
    """A refused import exits 2 and writes nothing."""

    def test_an_unknown_family(self):
        self.assertIn("NOPE", self._refused("NOPE"))

    def test_an_unknown_rule_of_a_known_family(self):
        self.assertIn("FILE-099", self._refused("FILE-099"))

    def test_one_unknown_name_among_valid_ones(self):
        self.assertIn("BODY-099", self._refused("FILE", "BODY-099"))

    def test_data_with_a_rule_that_is_not_approved(self):
        data = _approved()
        data["rules"] = [{**_rows_of("FILE")[0], "id": "MKD-FILE-099"}]
        self.write(data)
        self.assertIn("MKD-FILE-099", self._refused("HEAD"))

    def test_data_that_is_not_json(self):
        self.target.write_text("{", encoding="utf-8")
        self.assertIn("import_family:", self._refused("FILE"))

    def test_data_that_is_not_rule_data(self):
        self.target.write_text("{}", encoding="utf-8")
        self.assertIn("malformed", self._refused("FILE"))

    def test_an_approved_file_that_cannot_be_read(self):
        missing = self.target.with_name("missing.json")
        with mock.patch.object(import_family, "APPROVED", missing):
            self.assertIn("missing.json", self._refused("FILE"))
