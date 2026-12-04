# python-kind: test
"""Prove every rule against its contract, clause by clause.

Decision 010: every rule is proved against its contract, clause by
clause.

Each rule has testdata/golden/BSH-<ID>/clauses.txt. Every clause has a
positive case (the rule reports nothing) and a negative case (the rule
reports the recorded finding). The golden test proves each case gives
its recorded result; this test proves the manifests are complete: every
rule has clauses, every clause has both cases, and no case is left out.
"""
import glob
from pathlib import Path
import unittest

from bashcheck.rules.registry import all_rules
from tests.helpers import TESTDATA

GOLDEN = str(Path(TESTDATA, "golden"))


def read_manifest(rule_id):
    """Read the clause list of one rule.

    Args:
        rule_id: The rule.

    Returns:
        The clauses.
    """
    path = str(Path(GOLDEN, rule_id, "clauses.txt"))
    if not Path(path).exists():
        return None
    with open(path, encoding="utf-8") as handle:
        return [
            line.rstrip("\n").split("\t") for line in handle if line.strip()
        ]


def samples_of(rule_id):
    """Walk the golden samples of one rule.

    Args:
        rule_id: The rule.

    Yields:
        The kind, pass or fail, and the path of each sample.
    """
    for kind in ("pass", "fail"):
        for path in glob.glob(str(Path(GOLDEN, rule_id, kind, "*.sh"))):
            yield kind, path


class EveryRuleIsProvedClauseByClause(unittest.TestCase):
    def test_every_rule_has_a_manifest_with_clauses(self):
        for rule in all_rules():
            with self.subTest(rule=rule.rule_id):
                manifest = read_manifest(rule.rule_id)
                self.assertIsNotNone(
                    manifest,
                    f"{rule.rule_id} has no clauses.txt (python3 -B -m "
                    "tools.make_clauses)",
                )
                self.assertTrue(manifest)

    def test_every_clause_has_a_description_a_positive_and_a_negative_case(
        self,
    ):
        for rule in all_rules():
            manifest = read_manifest(rule.rule_id) or []
            short = rule.short_id
            for position, row in enumerate(manifest, 1):
                with self.subTest(rule=rule.rule_id, clause=position):
                    self.assertEqual(len(row), 4)
                    clause, text, positive, negative = row
                    self.assertEqual(clause, f"{short}.c{position}")
                    self.assertTrue(text.strip())
                    self.assertTrue(
                        Path(
                            GOLDEN, rule.rule_id, "pass", positive + ".sh"
                        ).exists()
                    )
                    self.assertTrue(
                        Path(
                            GOLDEN, rule.rule_id, "fail", negative + ".sh"
                        ).exists()
                    )

    def test_no_case_is_left_out_of_the_proof(self):
        for rule in all_rules():
            manifest = read_manifest(rule.rule_id) or []
            used = {
                "pass": {row[2] for row in manifest},
                "fail": {row[3] for row in manifest},
            }
            for kind, path in samples_of(rule.rule_id):
                name = Path(path).name[:-3]
                with self.subTest(rule=rule.rule_id, kind=kind, case=name):
                    self.assertIn(
                        name,
                        used[kind],
                        f"{rule.rule_id}/{kind}/{name} proves no clause",
                    )
