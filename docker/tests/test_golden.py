# python-kind: test
"""Golden tests (PRD AC6; test strategy section 2).

Every implemented rule judges each clause's pass sample as passing and
its fail sample as failing. The clauses are in tools/clauses/. A sample
with no clause, or a clause with no sample, fails. Each sample is run
through the orchestrator with that one rule, so the rule is judged as
the checker judges it, under the target the file itself has (decision
006).
"""
import unittest
from pathlib import Path

from dockerfilecheck import sources
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.registry import RULES
from tests.test_clauses import load as load_clauses

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "testdata" / "golden"
SUFFIX = ".Dockerfile"
CATALOGUE = Catalogue.load()


def judge(rule, sample: Path):
    """Run one rule alone on one sample file. The clock never reaches the limit."""
    [source] = sources.load(sample.parent, [sample.name])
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
                        GOLDEN / rule.rule_id / "pass" / f"{passing}{SUFFIX}",
                    )
                    self.assertEqual(
                        [
                            report_item
                            for report_item in passed.reports
                            if report_item.rule == rule.rule_id
                        ],
                        [],
                    )
                    failed = judge(
                        rule,
                        GOLDEN / rule.rule_id / "fail" / f"{failing}{SUFFIX}",
                    )
                    self.assertIn(rule.rule_id, failed.applied)
                    self.assertTrue(
                        [
                            report
                            for report in failed.reports
                            if report.rule == rule.rule_id
                        ]
                    )

    def test_no_sample_exists_without_a_clause(self):
        for cls in RULES:
            rule = cls()
            rows = [row for row in self.clauses if row[0] == rule.short_id]
            for folder, column in (("pass", 3), ("fail", 4)):
                named = {row[column] for row in rows}
                for sample in (GOLDEN / rule.rule_id / folder).glob(
                    "*" + SUFFIX
                ):
                    with self.subTest(rule=rule.rule_id, sample=sample.name):
                        self.assertTrue(sample.name.endswith(SUFFIX))
                        self.assertIn(sample.name[: -len(SUFFIX)], named)

    def test_the_judge_runs_one_rule_alone_on_a_sample(self):
        from tests.fakes import Fixed, catalogue, entry
        from dockerfilecheck.rules.base import Outcome
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "s.Dockerfile").write_bytes(b"FROM a\n")
            [source] = sources.load(Path(folder), ["s.Dockerfile"])
            rule = Fixed("DKF-TEST-001", Outcome(True))
            [result] = Orchestrator(
                catalogue(entry("DKF-TEST-001")),
                [rule],
                lambda: Deadline(lambda: 0),
            ).check([source])
            self.assertEqual(result.applied, ["DKF-TEST-001"])


if __name__ == "__main__":
    unittest.main()
