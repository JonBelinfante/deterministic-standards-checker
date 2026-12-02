# python-kind: test
"""Golden tests (PRD AC6; test strategy section 1).

Every implemented rule judges each clause's pass sample as passing and
its fail sample as failing. The clauses are in tools/clauses/. A sample
with no clause, or a clause with no sample, fails. Each sample is run
through the orchestrator with that one rule, so the rule is judged as
the checker judges it.
"""

from __future__ import annotations

from pathlib import Path
import unittest

from composecheck import sources, values
from composecheck.catalogue import Catalogue
from composecheck.deadline import Deadline
from composecheck.orchestrator import Orchestrator
from composecheck.rules.registry import RULES
from tests.test_clauses import load as load_clauses

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "testdata" / "golden"
CATALOGUE = Catalogue.load()


def judge(rule, sample: Path):
    """Run one rule alone on one sample file.

    The clock never reaches the limit. A sample's env file, if it has
    one (the same name with .env), is read as the --env-file would be.
    """
    env_path = sample.with_suffix(".env")
    env = values.parse(env_path.read_bytes()) if env_path.is_file() else {}
    [source] = sources.load(sample.parent, [sample.name], env=env)
    [result] = Orchestrator(
        CATALOGUE, [rule], lambda: Deadline(lambda: 0)
    ).check([source])
    return result


class GoldenSamples(unittest.TestCase):
    def setUp(self):
        self.clauses = load_clauses()

    def test_every_implemented_rule_has_a_clause_and_its_sample_folders(self):
        for cls in RULES:
            rule = cls()
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(
                    [row for row in self.clauses if row[0] == rule.short_id]
                )
                self.assertTrue((GOLDEN / rule.rule_id / "pass").is_dir())
                self.assertTrue((GOLDEN / rule.rule_id / "fail").is_dir())

    def test_each_clause_passes_and_fails_as_written(self):
        for cls in RULES:
            rule = cls()
            for row in [
                row for row in self.clauses if row[0] == rule.short_id
            ]:
                _, _, text, passing, failing = row
                with self.subTest(rule=rule.rule_id, clause=text):
                    passed = judge(
                        rule,
                        GOLDEN / rule.rule_id / "pass" / f"{passing}.yaml"
                    )
                    self.assertEqual(
                        [r for r in passed.reports if r.rule == rule.rule_id],
                        []
                    )
                    failed = judge(
                        rule,
                        GOLDEN / rule.rule_id / "fail" / f"{failing}.yaml"
                    )
                    self.assertIn(rule.rule_id, failed.applied)
                    self.assertTrue(
                        [r for r in failed.reports if r.rule == rule.rule_id]
                    )

    def test_a_component_is_not_applicable_to_a_complete_only_rule(self):
        rule = next(cls for cls in RULES if cls.rule_id == "CMP-STRUCT-003")()
        result = judge(
            rule,
            GOLDEN / rule.rule_id / "pass" / "component-without-services.yaml"
        )
        self.assertNotIn(rule.rule_id, result.applied)
        self.assertIn(rule.rule_id, result.not_applicable)

    def test_no_sample_exists_without_a_clause(self):
        for cls in RULES:
            rule = cls()
            rows = [row for row in self.clauses if row[0] == rule.short_id]
            for folder, column in (("pass", 3), ("fail", 4)):
                named = {row[column] for row in rows}
                for sample in (GOLDEN / rule.rule_id / folder).glob("*.yaml"):
                    with self.subTest(rule=rule.rule_id, sample=sample.name):
                        self.assertIn(sample.stem, named)
