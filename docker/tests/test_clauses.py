# python-kind: test
"""The clause lists in tools/clauses/ name the tests to write.

Every rule has clauses, with a pass case and a fail case each (PRD AC6).
The golden samples are checked against them when they exist.
"""
import importlib.util
from pathlib import Path
import unittest

from dockerfilecheck.catalogue import ID_PREFIX, Catalogue

ROOT = Path(__file__).resolve().parent.parent


def load():
    """Read every clause of the clause files.

    Returns:
        The rows of the clause files, in the order of the files.
    """
    rows = []
    for path in sorted((ROOT / "tools" / "clauses").glob("*.py")):
        spec = importlib.util.spec_from_file_location("clauses", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        rows.extend(module.CLAUSES)
    return rows


class TheClauseLists(unittest.TestCase):
    def test_every_rule_has_at_least_one_clause(self):
        found = {row[0] for row in load()}
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertIn(rule.id.replace(ID_PREFIX, ""), found)

    def test_every_clause_belongs_to_a_rule_and_has_text_and_two_cases(self):
        catalogue = Catalogue.load()
        for rule, number, text, positive, negative in load():
            with self.subTest(rule=rule, text=text):
                self.assertTrue(catalogue.has(ID_PREFIX + rule))
                self.assertEqual(number, 0)
                self.assertTrue(text and positive and negative)
                self.assertNotEqual(positive, negative)

    def test_no_clause_is_written_twice_for_a_rule(self):
        seen = set()
        for rule, _, text, _, _ in load():
            with self.subTest(rule=rule, text=text):
                self.assertNotIn((rule, text), seen)
                seen.add((rule, text))
