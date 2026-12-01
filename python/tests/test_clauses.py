# python-kind: test
"""Every rule has clauses, and every clause has samples (C-10, AC6)."""

from pathlib import Path
import unittest

from pythoncheck.rules import registry
from tools import make_clauses

GOLDEN = Path(__file__).resolve().parent.parent / "testdata" / "golden"


class EveryRuleHasClauses(unittest.TestCase):
    def test_each_rule_has_a_manifest_with_clauses(self):
        for rule in registry.all_rules():
            path = GOLDEN / rule.rule_id / "clauses.txt"
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(
                    path.exists(), f"{rule.rule_id} has no clauses"
                )
                self.assertTrue(path.read_text(encoding="utf-8").strip())

    def test_each_clause_names_a_pass_and_a_fail_sample(self):
        for rule in registry.all_rules():
            path = GOLDEN / rule.rule_id / "clauses.txt"
            for line in path.read_text(encoding="utf-8").splitlines():
                fields = line.split("\t")
                with self.subTest(rule=rule.rule_id, clause=fields[0]):
                    self.assertEqual(len(fields), 4)
                    self.assertTrue((GOLDEN / rule.rule_id / "pass"
                                     / f"{fields[2]}.py").exists())
                    self.assertTrue((GOLDEN / rule.rule_id / "fail"
                                     / f"{fields[3]}.py").exists())

    def test_the_clause_files_describe_only_rules_that_are_built(self):
        built = {rule.short_id for rule in registry.all_rules()}
        for short in make_clauses.load_clauses():
            with self.subTest(rule=short):
                self.assertIn(short, built)
