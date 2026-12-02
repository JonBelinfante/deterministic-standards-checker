# python-kind: test
"""The catalogue: the shape of rules.json, and what is refused.

See P2-2, PRD F10 and AC5.
"""
import json
import tempfile
import unittest
from pathlib import Path

from dockerfilecheck.catalogue import Catalogue, CatalogueError
from tests.fakes import entry

BASE = {"standard": {"name": "S", "version": 1}, "constitutionVersion": 1,
        "principles": [{"id": "P1", "name": "Fail predictably"}], "rules": []}


def data(*rules, **changes):
    return {**BASE, "rules": list(rules), **changes}


class TheShippedCatalogue(unittest.TestCase):
    def test_it_loads_and_names_the_standard(self):
        catalogue = Catalogue.load()
        self.assertEqual(
            (
                catalogue.standard_name,
                catalogue.standard_version,
                catalogue.constitution_version,
            ),
            ("Dockerfile standard", 1, 1),
        )
        self.assertEqual(
            sorted(catalogue.principles),
            ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"],
        )
        self.assertEqual(len(catalogue.sha256), 64)

    def test_every_rule_is_well_formed(self):
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertTrue(
                    rule.principles and rule.text and rule.why and rule.fix
                )
                self.assertIn(rule.targets, ("linux", "any"))

    def test_it_loads_from_a_path(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.json"
            path.write_text(
                json.dumps(data(entry("DKF-TEST-001"))), encoding="utf-8"
            )
            self.assertTrue(Catalogue.load(path).has("DKF-TEST-001"))


class TheLookup(unittest.TestCase):
    def test_a_rule_by_full_or_short_id(self):
        catalogue = Catalogue(data(entry("DKF-TEST-001")))
        self.assertEqual(
            catalogue.rule("DKF-TEST-001"), catalogue.rule("TEST-001")
        )
        self.assertTrue(catalogue.has("DKF-TEST-001"))
        self.assertFalse(catalogue.has("TEST-001"))
        with self.assertRaises(KeyError):
            catalogue.rule("TEST-002")


class WhatIsRefused(unittest.TestCase):
    def refused(self, *rules, **changes):
        with self.assertRaises(CatalogueError):
            Catalogue(data(*rules, **changes))

    def test_malformed_data(self):
        self.refused(standard={})
        self.refused({"id": "DKF-TEST-001"})

    def test_a_repeated_id(self):
        self.refused(entry("DKF-TEST-001"), entry("DKF-TEST-001"))

    def test_an_id_that_does_not_match_its_family(self):
        self.refused({**entry("DKF-OTHER-001")})
        self.refused({**entry("TEST-001")})

    def test_an_unknown_stage_target_or_principle(self):
        self.refused(entry("DKF-TEST-001", stage=5))
        self.refused(entry("DKF-TEST-001", targets="windows"))
        self.refused(entry("DKF-TEST-001", principles=("P9",)))

    def test_an_empty_text_reason_or_fix(self):
        for field in ("text", "why", "fix"):
            with self.subTest(field=field):
                self.refused({**entry("DKF-TEST-001"), field: "  "})


if __name__ == "__main__":
    unittest.main()
