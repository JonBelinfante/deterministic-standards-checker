# python-kind: test
"""Every built rule gives the recorded result on every golden sample.

A sample is `testdata/golden/MKD-<ID>/pass|fail/NAME.md` with a file
`NAME.expected` that lists the `line:column` of each finding of that
rule, and nothing for a passing sample. Each built rule is judged alone,
and a whole run must give it the same result (AC6, test strategy
section 2). No other `.md` file may be under `testdata/golden/`.

Samples are written before their rule is built, so a golden folder must
belong to a rule that Jon has approved, and only a built rule is run.
The runner is tested on samples in a temporary folder, so it is proved
before the first rule is built.
"""

from collections.abc import Sequence
import itertools
import json
from pathlib import Path
import tempfile
from typing import override
import unittest
from unittest import mock

from markdowncheck import catalogue, deadline
from markdowncheck.orchestrator import Orchestrator
from markdowncheck.rules import base, registry
from markdowncheck.sources import Source
from markdowncheck.syntax import parse, tree

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "testdata" / "golden"
APPROVED = ROOT / "docs" / "rules-approved.json"
SUFFIX = ".md"
PASS = "pass"
FAIL = "fail"
KINDS = (PASS, FAIL)
# A sample is a rule's folder, a kind and a file name.
SAMPLE_PARTS = 3

type Positions = list[tuple[int, ...]]


def _samples(golden: Path, rule_id: str, kind: str) -> list[Path]:
    return sorted((golden / rule_id / kind).glob(f"*{SUFFIX}"))


def _expected(path: Path) -> Positions:
    text = path.with_suffix(".expected").read_text(encoding="utf-8")
    return [
        tuple(int(number) for number in word.split(":"))
        for word in text.split()
    ]


def _source_of(path: Path) -> Source:
    data = path.read_bytes()
    return Source(path.name, data, parse.parse(data))


def _alone(rule: base.Rule, source: Source) -> Positions:
    outcome = rule.check(source)
    return sorted((found.line, found.column) for found in outcome.findings)


def _still_clock() -> int:
    return 0


def _in_a_whole_run(
    rule: base.Rule, source: Source, orchestrator: Orchestrator
) -> Positions:
    (result,) = orchestrator.check([source])
    return sorted(
        (report.line, report.column)
        for report in result.reports
        if report.rule == rule.rule_id
    )


def sample_problems(
    rule: base.Rule, orchestrator: Orchestrator, kind: str, path: Path
) -> list[str]:
    """List what is wrong with one sample of one rule.

    Args:
        rule: The rule.
        orchestrator: A run of every rule, this one among them.
        kind: `pass` or `fail`, the folder the sample is in.
        path: The sample.

    Returns:
        A sentence for each fault found.
    """
    name = f"{rule.rule_id} {kind}/{path.name}"
    if not path.with_suffix(".expected").is_file():
        return [f"{name} has no expected file"]
    want = _expected(path)
    if bool(want) != (kind == FAIL):
        return [f"{name} expects the wrong kind of result"]
    source = _source_of(path)
    found = []
    alone = _alone(rule, source)
    if alone != want:
        found.append(f"{name} gave {alone}, not {want}")
    whole = _in_a_whole_run(rule, source, orchestrator)
    if whole != want:
        found.append(f"{name} gave {whole} in a whole run, not {want}")
    return found


def problems(
    rule: base.Rule, orchestrator: Orchestrator, golden: Path
) -> list[str]:
    """List what is wrong with the samples of one rule.

    Args:
        rule: The rule.
        orchestrator: A run of every rule, this one among them.
        golden: The folder that holds a folder for each rule.

    Returns:
        A sentence for each missing kind of sample and each fault found
        in a sample.
    """
    found = []
    for kind in KINDS:
        paths = _samples(golden, rule.rule_id, kind)
        if not paths:
            found.append(f"{rule.rule_id} has no {kind} sample")
        for path in paths:
            found += sample_problems(rule, orchestrator, kind, path)
    return found


def _is_sample(parts: Sequence[str], path: Path) -> bool:
    if len(parts) != SAMPLE_PARTS or not path.is_file():
        return False
    _, kind, name = parts
    return kind in KINDS and name.endswith(SUFFIX)


def strays(golden: Path) -> list[str]:
    """List what ends in `.md` under the golden folder and is no sample.

    Only `MKD-<ID>/pass/NAME.md` and `MKD-<ID>/fail/NAME.md` are
    samples. The suffix is matched in any letter case, so that a file
    named `NOTES.MD` is found too.

    Args:
        golden: The folder that holds a folder for each rule. One that
            does not exist holds nothing.

    Returns:
        The paths, relative to the folder, in order.
    """
    found = []
    for path in golden.rglob("*"):
        parts = path.relative_to(golden).parts
        named = path.name.lower().endswith(SUFFIX)
        if named and not _is_sample(parts, path):
            found.append("/".join(parts))
    return sorted(found)


def _folders() -> list[str]:
    return sorted(path.name for path in GOLDEN.glob("*") if path.is_dir())


class TheGoldenSamples(unittest.TestCase):
    def test_no_other_md_file_is_under_the_golden_folder(self):
        self.assertEqual(strays(GOLDEN), [])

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
            for kind in KINDS:
                with self.subTest(rule=rule.rule_id, kind=kind):
                    self.assertTrue(_samples(GOLDEN, rule.rule_id, kind))

    def test_every_built_rule_has_clauses(self):
        for rule in registry.all_rules():
            path = GOLDEN / rule.rule_id / "clauses.txt"
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(path.is_file())

    def test_only_a_failing_sample_expects_a_finding(self):
        rules = registry.all_rules()
        for rule, kind in itertools.product(rules, KINDS):
            for path in _samples(GOLDEN, rule.rule_id, kind):
                with self.subTest(rule=rule.rule_id, sample=path.name):
                    self.assertEqual(bool(_expected(path)), kind == FAIL)

    def test_every_built_rule_gives_the_recorded_findings(self):
        rules = registry.all_rules()
        orchestrator = Orchestrator(
            catalogue.Catalogue.load(), rules, deadline.factory(_still_clock)
        )
        for rule in rules:
            with self.subTest(rule=rule.rule_id):
                self.assertEqual(problems(rule, orchestrator, GOLDEN), [])


class _ALongLine(base.TreeRule):
    """A fake rule that finds each line of over eight characters."""

    rule_id = "MKD-FAKE-001"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        return base.Outcome(True, tuple(
            base.Finding(number, 1, "a long line")
            for number, line in enumerate(source.lines, start=1)
            if len(line) > 8
        ))


class _SilentInAWholeRun(Orchestrator):
    """A run that loses every finding, unlike the rule run alone."""

    @override
    def join(self, rule, outcome):
        return []


DATA = catalogue.Catalogue({
    "standard": {"name": "Markdown standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "One"}],
    "rules": [{
        "id": "MKD-FAKE-001", "family": "FAKE", "stage": 3,
        "principles": ["P1"], "text": "t", "why": "w", "fix": "f",
    }],
})


class _Folder(unittest.TestCase):
    """A temporary golden folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def file(self, name: str, text: str = "") -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class TheRunnerItself(_Folder):
    """The runner must find a wrong sample or a wrong expectation."""

    def _sample(self, kind: str, name: str, text: str, want: str | None):
        stem = f"{_ALongLine.rule_id}/{kind}/{name}"
        self.file(f"{stem}.md", text)
        if want is not None:
            self.file(f"{stem}.expected", want)

    def _found(self, run: type[Orchestrator] = Orchestrator) -> list[str]:
        rule = _ALongLine()
        orchestrator = run(DATA, [rule], deadline.factory(_still_clock))
        return problems(rule, orchestrator, self.root)

    def test_correct_samples_give_no_problem(self):
        self._sample(PASS, "short", "Short.\n", "")
        self._sample(FAIL, "long", "Short.\nA longer line.\n", "2:1\n")
        self.assertEqual(self._found(), [])

    def test_a_rule_with_no_folder_has_neither_kind(self):
        self.assertEqual(self._found(), [
            "MKD-FAKE-001 has no pass sample",
            "MKD-FAKE-001 has no fail sample",
        ])

    def test_a_missing_kind_is_found(self):
        self._sample(PASS, "short", "Short.\n", "")
        self.assertEqual(self._found(), ["MKD-FAKE-001 has no fail sample"])

    def test_a_missing_expected_file_is_found(self):
        self._sample(PASS, "short", "Short.\n", None)
        self._sample(FAIL, "long", "A longer line.\n", "1:1")
        self.assertEqual(
            self._found(), ["MKD-FAKE-001 pass/short.md has no expected file"]
        )

    def test_a_passing_sample_that_expects_a_finding_is_found(self):
        self._sample(PASS, "short", "Short.\n", "1:1")
        self._sample(FAIL, "long", "A longer line.\n", "1:1")
        self.assertEqual(self._found(), [
            "MKD-FAKE-001 pass/short.md expects the wrong kind of result"
        ])

    def test_a_failing_sample_that_expects_nothing_is_found(self):
        self._sample(PASS, "short", "Short.\n", "")
        self._sample(FAIL, "long", "A longer line.\n", "")
        self.assertEqual(self._found(), [
            "MKD-FAKE-001 fail/long.md expects the wrong kind of result"
        ])

    def test_a_finding_in_a_passing_sample_is_found(self):
        self._sample(PASS, "short", "A longer line.\n", "")
        self._sample(FAIL, "long", "A longer line.\n", "1:1")
        self.assertEqual(self._found(), [
            "MKD-FAKE-001 pass/short.md gave [(1, 1)], not []",
            "MKD-FAKE-001 pass/short.md gave [(1, 1)] in a whole run, not []",
        ])

    def test_a_wrong_position_is_found(self):
        self._sample(PASS, "short", "Short.\n", "")
        self._sample(FAIL, "long", "A longer line.\n", "1:3")
        self.assertEqual(self._found(), [
            "MKD-FAKE-001 fail/long.md gave [(1, 1)], not [(1, 3)]",
            "MKD-FAKE-001 fail/long.md gave [(1, 1)] in a whole run, "
            "not [(1, 3)]",
        ])

    def test_a_missing_finding_is_found(self):
        self._sample(PASS, "short", "Short.\n", "")
        self._sample(FAIL, "long", "A longer line.\n", "1:1 2:1")
        self.assertEqual(len(self._found()), 2)

    def test_several_positions_are_read_in_order(self):
        self._sample(PASS, "short", "Short.\n", "")
        text = "A longer line.\nAnother line.\n"
        self._sample(FAIL, "two", text, "1:1\n2:1")
        self.assertEqual(self._found(), [])

    def test_a_whole_run_that_differs_from_the_rule_alone_is_found(self):
        self._sample(PASS, "short", "Short.\n", "")
        self._sample(FAIL, "long", "A longer line.\n", "1:1")
        self.assertEqual(self._found(_SilentInAWholeRun), [
            "MKD-FAKE-001 fail/long.md gave [] in a whole run, not [(1, 1)]"
        ])


class TheStrays(_Folder):
    """Only the `.md` files of `pass` and `fail` are samples."""

    def test_a_folder_that_does_not_exist_holds_none(self):
        self.assertEqual(strays(self.root / "golden"), [])

    def test_samples_are_not_strays(self):
        self.file("MKD-FAKE-001/pass/short.md")
        self.file("MKD-FAKE-001/fail/long.md")
        self.assertEqual(strays(self.root), [])

    def test_files_with_another_suffix_are_not_strays(self):
        for name in ("clauses.txt", "bytes.json", "pass/short.expected"):
            self.file(f"MKD-FAKE-001/{name}")
        self.assertEqual(strays(self.root), [])

    def test_each_misplaced_file_is_named(self):
        names = [
            "README.md",
            ".md",
            "pass/no-rule.md",
            "MKD-FAKE-001/notes.md",
            "MKD-FAKE-001/other/x.md",
            "MKD-FAKE-001/pass/nested/x.md",
            "MKD-FAKE-001/fail/nested/x.md",
            "MKD-FAKE-001/NOTES.MD",
            "MKD-FAKE-001/pass/capitals.MD",
            "MKD-FAKE-001/fail/mixed.Md",
        ]
        for name in names:
            with self.subTest(name=name):
                path = self.file(name)
                self.assertEqual(strays(self.root), [name])
                path.unlink()

    def test_a_folder_named_like_a_sample_is_named(self):
        (self.root / "MKD-FAKE-001" / "pass" / "folder.md").mkdir(
            parents=True
        )
        self.assertEqual(strays(self.root), ["MKD-FAKE-001/pass/folder.md"])

    def test_several_are_named_in_order(self):
        self.file("MKD-FAKE-001/b.md")
        self.file("MKD-FAKE-001/a.md")
        self.assertEqual(
            strays(self.root), ["MKD-FAKE-001/a.md", "MKD-FAKE-001/b.md"]
        )

    def test_a_stray_file_fails_the_test_of_the_golden_folder(self):
        self.file("MKD-FAKE-001/notes.md")
        result = unittest.TestResult()
        with mock.patch(f"{__name__}.GOLDEN", self.root):
            TheGoldenSamples(
                "test_no_other_md_file_is_under_the_golden_folder"
            ).run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1)
        self.assertIn("MKD-FAKE-001/notes.md", result.failures[0][1])
