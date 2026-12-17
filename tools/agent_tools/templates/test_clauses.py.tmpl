# python-kind: test
"""Every clause belongs to an approved rule and names real samples.

Clauses are written before their rules are built, so they are checked
against the approved rule texts and not against the catalogue.
"""

import json
from pathlib import Path
import unittest

from tools import make_clauses

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"


class TheClauses(unittest.TestCase):
    def test_the_clause_files_describe_only_approved_rules(self):
        clauses = make_clauses.load_clauses()
        approved = set()
        if clauses:
            data = json.loads(APPROVED.read_text(encoding="utf-8"))
            approved = {rule["id"] for rule in data["rules"]}
        for short in clauses:
            with self.subTest(rule=short):
                self.assertIn(make_clauses.PREFIX + short, approved)

    def test_every_clause_names_samples_that_exist(self):
        for short, clauses in make_clauses.load_clauses().items():
            with self.subTest(rule=short):
                self.assertEqual(make_clauses.missing(short, clauses), [])
