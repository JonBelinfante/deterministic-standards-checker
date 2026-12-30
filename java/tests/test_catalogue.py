# python-kind: test
"""The rule catalogue (T0-3): the shape of every entry."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue

APPROVED = (
    Path(__file__).resolve().parent.parent / "docs" / "rules-approved.json"
)
RULE = {
    "id": "JAV-DOC-001",
    "family": "DOC",
    "stage": 3,
    "principles": ["P2", "P3"],
    "text": "Every public method has a Javadoc comment.",
    "why": "A public name is used by others.",
    "fix": "Add a Javadoc comment.",
    "profiles": ["A", "L"],
}
DATA = {
    "standard": {"name": "Java standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [
        {"id": "P1", "name": "One"},
        {"id": "P2", "name": "Two"},
        {"id": "P3", "name": "Three"},
    ],
    "rules": [RULE],
}


def _data_with(**changes) -> dict[str, object]:
    rule = {**RULE, **changes}
    return {**copy.deepcopy(DATA), "rules": [rule]}


def _refused(data: dict[str, object]) -> str:
    with unittest.TestCase().assertRaises(catalogue.CatalogueError) as caught:
        catalogue.Catalogue(data)
    return str(caught.exception)


class TheShippedData(unittest.TestCase):
    def test_it_loads_and_names_the_standard(self):
        found = catalogue.Catalogue.load()
        self.assertEqual(found.standard_name, "Java standard")
        self.assertEqual(found.standard_version, 1)
        self.assertEqual(len(found.sha256), 64)


class TheApprovedFile(unittest.TestCase):
    def test_every_row_is_accepted(self):
        data = json.loads(APPROVED.read_text(encoding="utf-8"))
        found = catalogue.Catalogue(data)
        self.assertEqual(len(found.rules), 135)
        self.assertEqual(found.rule("STRUCT-001").profiles, ("A", "L", "T"))


class TheProfiles(unittest.TestCase):
    def test_the_letters_are_a_l_and_t(self):
        self.assertEqual(catalogue.PROFILE_LETTERS, ("A", "L", "T"))

    def test_the_letter_s_is_refused(self):
        message = _refused(_data_with(profiles=["S", "L"]))
        self.assertIn("profile 'S'", message)

    def test_an_unknown_letter_or_no_profile_is_refused(self):
        self.assertIn("profile 'X'", _refused(_data_with(profiles=["X"])))
        self.assertIn("no profile", _refused(_data_with(profiles=[])))


class TheEntries(unittest.TestCase):
    def test_a_rule_is_read_and_found_by_either_identifier(self):
        found = catalogue.Catalogue(DATA)
        rule = found.rule("DOC-001")
        self.assertEqual(rule, found.rule("JAV-DOC-001"))
        self.assertEqual(rule.profiles, ("A", "L"))
        self.assertTrue(found.has("JAV-DOC-001"))
        self.assertFalse(found.has("JAV-DOC-002"))
        with self.assertRaises(KeyError):
            found.rule("DOC-002")

    def test_a_repeated_identifier(self):
        data = _data_with()
        data["rules"].append(dict(RULE))
        self.assertEqual(_refused(data), "rule JAV-DOC-001 appears twice")

    def test_a_stage_that_is_not_1_to_4(self):
        for stage in (0, 5, "3", None):
            with self.subTest(stage=stage):
                self.assertIn("stage", _refused(_data_with(stage=stage)))

    def test_a_rule_with_no_principle(self):
        self.assertIn(
            "cites no principle", _refused(_data_with(principles=[]))
        )

    def test_an_unknown_principle(self):
        self.assertIn(
            "unknown principle P9",
            _refused(_data_with(principles=["P1", "P9"])),
        )

    def test_an_empty_text_reason_or_fix(self):
        for name in ("text", "why", "fix"):
            with self.subTest(name=name):
                self.assertEqual(
                    _refused(_data_with(**{name: "  "})),
                    f"rule JAV-DOC-001 has no {name}",
                )

    def test_data_that_is_missing_a_key_or_of_the_wrong_type(self):
        broken = copy.deepcopy(DATA)
        del broken["standard"]
        self.assertIn("malformed", _refused(broken))
        broken = copy.deepcopy(DATA)
        del broken["rules"][0]["fix"]
        self.assertIn("malformed", _refused(broken))
        self.assertIn("malformed", _refused({**DATA, "rules": 3}))

    def test_a_file_that_is_not_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaises(catalogue.CatalogueError):
                catalogue.Catalogue.load(path)
            path.write_bytes(b"\xff")
            with self.assertRaises(catalogue.CatalogueError):
                catalogue.Catalogue.load(path)
