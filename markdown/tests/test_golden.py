# python-kind: test
"""Every built rule gives the recorded result on every golden sample.

Samples are written before their rule is built, so a golden folder must
belong to a rule that Jon has approved, and only a built rule is run.
"""

import json
from pathlib import Path
import unittest

from markdowncheck.rules import registry
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "testdata" / "golden"
APPROVED = ROOT / "docs" / "rules-approved.json"
SUFFIX = ".md"


def _expected(path: Path) -> list[tuple[int, ...]]:
    text = path.with_suffix(".expected").read_text(encoding="utf-8")
    return [
        tuple(int(number) for number in word.split(":"))
        for word in text.split()
    ]


def _actual(rule, path: Path) -> list[tuple[int, ...]]:
    data = path.read_bytes()
    outcome = rule.check(Source(path.name, data, parse.parse(data)))
    return sorted((found.line, found.column) for found in outcome.findings)


def _folders() -> list[str]:
    return sorted(path.name for path in GOLDEN.glob("*") if path.is_dir())


class TheGoldenSamples(unittest.TestCase):
    def test_every_folder_belongs_to_an_approved_rule(self):
        folders = _folders()
        approved = set()
        if folders:
            data = json.loads(APPROVED.read_text(encoding="utf-8"))
            approved = {rule["id"] for rule in data["rules"]}
        unknown = [name for name in folders if name not in approved]
        self.assertEqual(unknown, [])

    def test_every_built_rule_has_both_kinds_of_sample(self):
        for rule in registry.all_rules():
            for kind in ("pass", "fail"):
                folder = GOLDEN / rule.rule_id / kind
                with self.subTest(rule=rule.rule_id, kind=kind):
                    self.assertTrue(list(folder.glob(f"*{SUFFIX}")))

    def test_every_built_rule_has_clauses(self):
        for rule in registry.all_rules():
            path = GOLDEN / rule.rule_id / "clauses.txt"
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(path.is_file())

    def test_only_a_failing_sample_expects_a_finding(self):
        for rule in registry.all_rules():
            for path in sorted((GOLDEN / rule.rule_id).glob(f"*/*{SUFFIX}")):
                fails = path.parent.name == "fail"
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(bool(_expected(path)), fails)

    def test_every_built_rule_gives_the_recorded_findings(self):
        for rule in registry.all_rules():
            for path in sorted((GOLDEN / rule.rule_id).glob(f"*/*{SUFFIX}")):
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(_actual(rule, path), _expected(path))
