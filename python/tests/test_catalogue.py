# python-kind: test
"""The rule catalogue (C-2): the shape of every entry."""

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from pythoncheck import catalogue

RULE = {
    "id": "PYT-DOC-001",
    "family": "DOC",
    "stage": 3,
    "principles": ["P2", "P3"],
    "text": "Every public function has a docstring.",
    "why": "A public name is used by others.",
    "fix": "Add a docstring.",
    "profiles": ["S", "L"],
}
DATA = {
    "standard": {"name": "Python standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "One"}, {"id": "P2", "name": "Two"},
                   {"id": "P3", "name": "Three"}],
    "rules": [RULE],
}


def _data_with(**changes) -> dict[str, object]:
    rule = {**RULE, **changes}
    return {**copy.deepcopy(DATA), "rules": [rule]}


class TheShippedData(unittest.TestCase):
    def test_it_loads_and_names_the_standard(self):
        found = catalogue.Catalogue.load()
        self.assertEqual(found.standard_name, "Python standard")
        self.assertEqual(found.standard_version, 1)
        self.assertEqual(found.constitution_version, 1)

    def test_it_holds_the_eight_principles(self):
        found = catalogue.Catalogue.load()
        self.assertEqual(list(found.principles),
                         ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"])
        self.assertEqual(found.principles["P8"].name,
                         "Observable: every run leaves a trail")

    def test_the_hash_is_the_hash_of_the_file(self):
        path = Path(catalogue.__file__).parent / "data" / "rules.json"
        expected = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(catalogue.Catalogue.load().sha256, expected)
        self.assertEqual(catalogue.Catalogue.load(path).sha256, expected)

    def test_every_entry_is_valid(self):
        for rule in catalogue.Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertTrue(rule.id.startswith("PYT-" + rule.family))


class TheEntries(unittest.TestCase):
    def test_a_valid_entry_is_kept_as_written(self):
        found = catalogue.Catalogue(DATA)
        (rule,) = found.rules
        self.assertEqual(rule.id, "PYT-DOC-001")
        self.assertEqual(rule.stage, 3)
        self.assertEqual(rule.principles, ("P2", "P3"))
        self.assertEqual(rule.profiles, ("S", "L"))
        self.assertEqual(rule.text, RULE["text"])

    def test_a_rule_is_found_by_full_or_short_identifier(self):
        found = catalogue.Catalogue(DATA)
        self.assertIs(found.rule("PYT-DOC-001"), found.rule("DOC-001"))
        self.assertTrue(found.has("PYT-DOC-001"))
        self.assertFalse(found.has("DOC-001"))
        with self.assertRaises(KeyError):
            found.rule("DOC-002")

    def test_an_entry_does_not_change(self):
        (rule,) = catalogue.Catalogue(DATA).rules
        with self.assertRaises(AttributeError):
            rule.text = "other"


class TheRefusals(unittest.TestCase):
    def _refused(self, data: dict[str, object]) -> str:
        with self.assertRaises(catalogue.CatalogueError) as caught:
            catalogue.Catalogue(data)
        return str(caught.exception)

    def test_an_identifier_that_does_not_match_its_family(self):
        self.assertIn(
            "does not match", self._refused(_data_with(id="PYT-X-1"))
        )
        self.assertIn("does not match",
                      self._refused(_data_with(id="DOC-001")))

    def test_a_repeated_identifier(self):
        data = _data_with()
        data["rules"].append(dict(RULE))
        self.assertEqual(self._refused(data),
                         "rule PYT-DOC-001 appears twice")

    def test_a_stage_that_is_not_1_to_4(self):
        for stage in (0, 5, "3", None):
            with self.subTest(stage=stage):
                self.assertIn("stage", self._refused(_data_with(stage=stage)))

    def test_an_unknown_principle(self):
        self.assertIn("unknown principle P9",
                      self._refused(_data_with(principles=["P1", "P9"])))

    def test_a_profile_that_is_not_s_l_or_t(self):
        self.assertIn("profile 'X'", self._refused(_data_with(profiles=["X"])))
        self.assertIn("no profile", self._refused(_data_with(profiles=[])))

    def test_an_empty_text_reason_or_fix(self):
        for name in ("text", "why", "fix"):
            with self.subTest(name=name):
                self.assertEqual(self._refused(_data_with(**{name: "  "})),
                                 f"rule PYT-DOC-001 has no {name}")

    def test_data_that_is_missing_a_key(self):
        broken = copy.deepcopy(DATA)
        del broken["standard"]
        self.assertIn("malformed", self._refused(broken))
        broken = copy.deepcopy(DATA)
        del broken["rules"][0]["fix"]
        self.assertIn("malformed", self._refused(broken))

    def test_data_of_the_wrong_type(self):
        self.assertIn("malformed", self._refused({**DATA, "rules": 3}))
        self.assertIn("malformed", self._refused({**DATA, "principles": [1]}))

    def test_a_file_that_is_not_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaises(catalogue.CatalogueError):
                catalogue.Catalogue.load(path)
            path.write_bytes(b"\xff")
            with self.assertRaises(catalogue.CatalogueError):
                catalogue.Catalogue.load(path)

    def test_a_file_that_is_read_from_a_path(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.json"
            path.write_text(json.dumps(DATA), encoding="utf-8")
            found = catalogue.Catalogue.load(path)
        self.assertEqual(len(found.rules), 1)
