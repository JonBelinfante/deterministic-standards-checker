# python-kind: test
"""The sample corpus as an oracle (test strategy section 6).

See delivery plan 1, "the corpus is the oracle". For every file of
`corpus/` and every rule built so far, the rule reports the file exactly
when `corpus/expected.json` says it should. A file that is not listed is
expected to break no rule. A rule that fires on a good file, or stays
silent on its failing file, is wrong until shown otherwise. The list
grows with each family; a file may name rules not built yet.
"""
import json
import unittest
from pathlib import Path

from dockerfilecheck import sources
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.registry import RULES

CORPUS = Path(__file__).resolve().parent.parent / "corpus"
EXPECTED = json.loads((CORPUS / "expected.json").read_text(encoding="utf-8"))
FILES = sorted(
    path.relative_to(CORPUS).as_posix()
    for path in CORPUS.rglob("*.Dockerfile")
)


# The failure files whose rule was dropped in phase B (decision 001: a health check, a CMD and a used stage are not required).
# Each stays in the corpus as a record, and the checker reports nothing on it.
DROPPED = {
    "failures/F-CMD-04-no-cmd-and-no-entrypoint.Dockerfile"
    : "a CMD or ENTRYPOINT is not required (decision D3)",
    "failures/F-HLTH-01-server-image-expose-with-no-healthcheck.Dockerfile"
    : "a health check is not required (decision D1)",
    "failures/F-STAGE-03-a-stage-that-nothing-uses.Dockerfile"
    : "an unused stage is not judged (no rule; Docker's own check covers it)",
}


class TheCorpusContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orchestrator = Orchestrator(
            Catalogue.load(),
            [rule() for rule in RULES],
            lambda: Deadline(lambda: 0),
        )
        cls.broken = {}
        for name in FILES:
            [result] = cls.orchestrator.check(sources.load(CORPUS, [name]))
            cls.broken[name] = {report.rule for report in result.reports}

    def test_every_listed_file_exists(self):
        for name in EXPECTED:
            with self.subTest(file=name):
                self.assertIn(name, FILES)

    def test_every_listed_rule_has_the_shape_of_a_rule_id(self):
        for name, rules in EXPECTED.items():
            for rule in rules:
                with self.subTest(file=name, rule=rule):
                    self.assertRegex(rule, r"^DKF-[A-Z]+-\d{3}$")

    def test_each_built_rule_reports_exactly_the_files_that_are_expected_to_break_it(self):
        built = {rule.rule_id for rule in RULES}
        for name in FILES:
            expected = set(EXPECTED.get(name, [])) & built
            with self.subTest(file=name):
                self.assertEqual(self.broken[name], expected)

    def test_the_three_dropped_rule_failures_are_silent_and_every_other_failure_file_is_reported(self):
        failures = [name for name in FILES if name.startswith("failures/")]
        self.assertEqual(len(failures), 69)
        for name in failures:
            with self.subTest(file=name):
                if name in DROPPED:
                    self.assertEqual(self.broken[name], set())
                else:
                    self.assertTrue(self.broken[name])

    def test_every_good_and_near_miss_file_is_clean(self):
        good = [
            name
            for name in FILES
            if "/" not in name and not name.startswith("9")
        ]
        good += [name for name in FILES if name.startswith("near-miss/")]
        self.assertEqual(len(good), 37 + 12)
        for name in good:
            with self.subTest(file=name):
                self.assertEqual(self.broken[name], set())

    def test_every_built_rule_has_a_failing_file(self):
        failing = {rule for rules in EXPECTED.values() for rule in rules}
        for rule in RULES:
            with self.subTest(rule=rule.rule_id):
                self.assertIn(rule.rule_id, failing)


if __name__ == "__main__":
    unittest.main()
