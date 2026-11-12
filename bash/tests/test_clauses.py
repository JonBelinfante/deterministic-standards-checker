"""Decision 010: every rule is proved against its contract, clause by clause.

Each rule has testdata/golden/BSH-<ID>/clauses.txt. Every clause has a positive case (the rule reports nothing) and a
negative case (the rule reports the recorded finding). The golden test proves each case gives its recorded result; this
test proves the manifests are complete: every rule has clauses, every clause has both cases, and no case is left out.
"""
import glob
import os
import unittest

from bashcheck.rules.registry import all_rules
from tests.helpers import TESTDATA

GOLDEN = os.path.join(TESTDATA, "golden")


def read_manifest(rule_id):
    path = os.path.join(GOLDEN, rule_id, "clauses.txt")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f if line.strip()]


class EveryRuleIsProvedClauseByClause(unittest.TestCase):
    def test_every_rule_has_a_manifest_with_clauses(self):
        for rule in all_rules():
            with self.subTest(rule=rule.id):
                manifest = read_manifest(rule.id)
                self.assertIsNotNone(manifest, f"{rule.id} has no clauses.txt (python3 -B -m tools.make_clauses)")
                self.assertTrue(manifest)

    def test_every_clause_has_a_description_a_positive_and_a_negative_case(self):
        for rule in all_rules():
            manifest = read_manifest(rule.id) or []
            short = rule.short_id
            for position, row in enumerate(manifest, 1):
                with self.subTest(rule=rule.id, clause=position):
                    self.assertEqual(len(row), 4)
                    clause, text, positive, negative = row
                    self.assertEqual(clause, f"{short}.c{position}")
                    self.assertTrue(text.strip())
                    self.assertTrue(os.path.exists(os.path.join(GOLDEN, rule.id, "pass", positive + ".sh")))
                    self.assertTrue(os.path.exists(os.path.join(GOLDEN, rule.id, "fail", negative + ".sh")))

    def test_no_case_is_left_out_of_the_proof(self):
        for rule in all_rules():
            manifest = read_manifest(rule.id) or []
            used = {"pass": {row[2] for row in manifest}, "fail": {row[3] for row in manifest}}
            for kind in ("pass", "fail"):
                for path in glob.glob(os.path.join(GOLDEN, rule.id, kind, "*.sh")):
                    name = os.path.basename(path)[:-3]
                    with self.subTest(rule=rule.id, kind=kind, case=name):
                        self.assertIn(name, used[kind], f"{rule.id}/{kind}/{name} proves no clause")


if __name__ == "__main__":
    unittest.main()
