# python-kind: test
"""Every rule is implemented and sampled (P9-2; section 9).

Every rule in the catalogue is implemented and has its clause manifest;
every rule's samples are the ones its clauses name (test_make_clauses
checks the samples themselves).
"""

from __future__ import annotations

from pathlib import Path
import unittest

from composecheck.catalogue import Catalogue
from composecheck.rules.registry import RULES
from tools import make_clauses

GOLDEN = Path(__file__).resolve().parent.parent / "testdata" / "golden"


class TheCoverage(unittest.TestCase):
    def test_every_catalogue_rule_is_implemented_once(self):
        catalogue = {rule.id for rule in Catalogue.load().rules}
        implemented = [cls.rule_id for cls in RULES]
        self.assertEqual(sorted(implemented), sorted(catalogue))
        self.assertEqual(len(implemented), len(set(implemented)))

    def test_every_rule_has_a_manifest_with_clauses(self):
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                manifest = GOLDEN / rule.id / "clauses.txt"
                self.assertTrue(manifest.is_file())
                self.assertTrue(manifest.read_text(encoding="utf-8").strip())

    def test_the_clause_tables_name_no_missing_sample(self):
        _, problems = make_clauses.render()
        self.assertEqual(problems, [])
