# python-kind: test
"""Every rule gives the recorded result on every golden sample (C-10.

AC6).

A sample is `testdata/golden/PYT-<ID>/pass|fail/NAME.py` with a file
`NAME.expected` that lists the `line:column` of each finding of that
rule, and nothing for a passing sample. The golden runner judges the
named rule alone. The other rules may report on the sample.
"""

from pathlib import Path
import tempfile
import unittest
from typing import override

from pythoncheck import catalogue, deadline
from pythoncheck.orchestrator import Orchestrator
from pythoncheck.rules import base, registry
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

GOLDEN = Path(__file__).resolve().parent.parent / "testdata" / "golden"
KINDS = ("pass", "fail")


def _samples(root: Path, rule_id: str, kind: str) -> list[object]:
    return sorted((root / rule_id / kind).glob("*.py"))


def _expected(path: Path) -> list[object]:
    text = path.with_suffix(".expected").read_text(encoding="utf-8")
    return [
        tuple(int(number) for number in word.split(":"))
        for word in text.split()
    ]


def _source_of(path: Path) -> Source:
    data = path.read_bytes()
    return Source(path.name, data, parse.parse(data))


def problems(rule: base.Rule, root: Path) -> list[object]:
    """List what is wrong with the samples of one rule.

    Args:
        rule: The rule.
        root: The root folder.

    Returns:
        A sentence for each fault found in the samples.
    """
    found = []
    for kind in KINDS:
        paths = _samples(root, rule.rule_id, kind)
        if not paths:
            found.append(f"{rule.rule_id} has no {kind} sample")
        for path in paths:
            found += sample_problems(rule, kind, path)
    return found


def sample_problems(rule: base.Rule, kind: str, path: Path) -> list[object]:
    """List what is wrong with one sample.

    Args:
        rule: The rule.
        kind: The kind.
        path: The path.

    Returns:
        A sentence for each fault found in the sample.
    """
    name = f"{rule.rule_id} {kind}/{path.name}"
    if not path.with_suffix(".expected").exists():
        return [f"{name} has no expected file"]
    want = _expected(path)
    if bool(want) != (kind == "fail"):
        return [f"{name} expects the wrong kind of result"]
    got = [
        (item.line, item.column)
        for item in rule.check(_source_of(path)).findings
    ]
    return [] if got == want else [f"{name} gave {got}, not {want}"]


class EveryRuleGivesTheRecordedResult(unittest.TestCase):
    def test_each_rule_on_each_of_its_samples(self):
        for rule in registry.all_rules():
            with self.subTest(rule=rule.rule_id):
                self.assertEqual(problems(rule, GOLDEN), [])

    def test_every_folder_of_samples_belongs_to_a_rule(self):
        known = {rule.rule_id for rule in registry.all_rules()}
        for folder in sorted(GOLDEN.glob("PYT-*")):
            with self.subTest(folder=folder.name):
                self.assertIn(folder.name, known)

    def test_the_whole_run_gives_the_rule_the_result_it_gives_alone(self):
        data = catalogue.Catalogue.load()
        rules = registry.all_rules()
        orchestrator = Orchestrator(data, rules, deadline.factory())
        for rule in rules:
            for path in _samples(GOLDEN, rule.rule_id, "fail"):
                (result,) = orchestrator.check([_source_of(path)])
                got = [(raw.line, raw.column) for raw in result.reports
                       if raw.rule == rule.rule_id]
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(got, _expected(path))


class _ALongLine(base.TokenRule):
    rule_id = "PYT-FAKE-001"

    @override
    def check_tokens(self, found, source):
        return base.Outcome(
            True,
            tuple(
                base.at_token(item, "long")
                for item in found
                if len(item.text) > 8
            ),
        )


class TheRunnerItself(unittest.TestCase):
    """The runner must find a wrong expectation."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def sample(self, kind: str, name: str, text: str, want: str | None):
        path = self.root / _ALongLine.rule_id / kind / f"{name}.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        if want is not None:
            path.with_suffix(".expected").write_text(want, encoding="utf-8")

    def test_correct_samples_give_no_problem(self):
        self.sample("pass", "short", "x = 1\n", "")
        self.sample("fail", "long", "x = 1\nabcdefghij = 2\n", "2:1")
        self.assertEqual(problems(_ALongLine(), self.root), [])

    def test_a_missing_kind_is_found(self):
        self.sample("pass", "short", "x = 1\n", "")
        self.assertEqual(problems(_ALongLine(), self.root),
                         ["PYT-FAKE-001 has no fail sample"])

    def test_a_missing_expected_file_is_found(self):
        self.sample("pass", "short", "x = 1\n", None)
        self.sample("fail", "long", "abcdefghij = 2\n", "1:1")
        self.assertEqual(problems(_ALongLine(), self.root),
                         ["PYT-FAKE-001 pass/short.py has no expected file"])

    def test_a_pass_sample_that_expects_findings_is_found(self):
        self.sample("pass", "short", "x = 1\n", "1:1")
        self.sample("fail", "long", "abcdefghij = 2\n", "1:1")
        self.assertEqual(
            problems(_ALongLine(), self.root),
            ["PYT-FAKE-001 pass/short.py expects the wrong kind of result"])

    def test_a_fail_sample_that_expects_nothing_is_found(self):
        self.sample("pass", "short", "x = 1\n", "")
        self.sample("fail", "long", "abcdefghij = 2\n", "")
        self.assertEqual(
            problems(_ALongLine(), self.root),
            ["PYT-FAKE-001 fail/long.py expects the wrong kind of result"])

    def test_a_result_that_differs_from_the_expected_one_is_found(self):
        self.sample("pass", "short", "abcdefghij = 1\n", "")
        self.sample("fail", "long", "abcdefghij = 2\n", "1:3")
        self.assertEqual(
            problems(_ALongLine(), self.root),
            ["PYT-FAKE-001 pass/short.py gave [(1, 1)], not []",
             "PYT-FAKE-001 fail/long.py gave [(1, 1)], not [(1, 3)]"])

    def test_several_positions_are_read_in_order(self):
        self.sample("fail", "two", "abcdefghij = abcdefghijk\n", "1:1 1:14")
        path = self.root / _ALongLine.rule_id / "fail" / "two.py"
        self.assertEqual(_expected(path), [(1, 1), (1, 14)])
        self.assertEqual(sample_problems(_ALongLine(), "fail", path), [])
