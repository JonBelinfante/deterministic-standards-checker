# python-kind: test
"""Every clause belongs to an approved rule and names real samples.

Clauses are written before their rules are built, so they are checked
against the approved rule texts and not against the catalogue. A rule
that is built must have clauses. The tool that writes the manifests is
tested on clause files and `.md` samples in a temporary folder.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from markdowncheck.rules import registry
from tools import make_clauses

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"


class TheClauses(unittest.TestCase):
    def test_the_clause_files_describe_only_approved_rules(self):
        clauses = make_clauses.load_clauses()
        approved = set()
        if clauses:
            data = json.loads(APPROVED.read_text(encoding="utf-8"))
            approved = {rule["id"] for rule in data["rules"]}
        for short in clauses:
            with self.subTest(rule=short):
                self.assertIn(make_clauses.PREFIX + short, approved)

    def test_every_built_rule_has_clauses(self):
        clauses = make_clauses.load_clauses()
        for rule in registry.all_rules():
            with self.subTest(rule=rule.rule_id):
                self.assertIn(rule.short_id, clauses)

    def test_every_clause_names_samples_that_exist(self):
        for short, clauses in make_clauses.load_clauses().items():
            with self.subTest(rule=short):
                self.assertEqual(make_clauses.missing(short, clauses), [])


class _Tree(unittest.TestCase):
    """Temporary folders of clauses and samples for the tool to use."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.lists = root / "clauses"
        self.golden = root / "golden"
        self.lists.mkdir()
        self.golden.mkdir()
        patcher = mock.patch.multiple(
            make_clauses, CLAUSES_DIR=self.lists, GOLDEN=self.golden
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def clauses(self, name: str, rows: list[tuple[object, ...]]) -> None:
        path = self.lists / name
        path.write_text(f"CLAUSES = {rows!r}\n", encoding="utf-8")

    def sample(self, name: str) -> None:
        path = self.golden / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")


class TheLists(_Tree):
    """The clause files are read in order and numbered for each rule."""

    def test_no_folder_holds_no_clauses(self):
        self.assertEqual(make_clauses.load_clauses(self.lists / "none"), {})

    def test_clauses_are_numbered_from_one_for_each_rule(self):
        self.clauses("b.py", [("HEAD-002", 0, "third", "e", "f")])
        self.clauses("a.py", [
            ("HEAD-001", 0, "first", "a", "b"),
            ("HEAD-002", 0, "second", "c", "d"),
        ])
        self.assertEqual(make_clauses.load_clauses(self.lists), {
            "HEAD-001": [(1, "first", "a", "b")],
            "HEAD-002": [(1, "second", "c", "d"), (2, "third", "e", "f")],
        })


class TheMissingSamples(_Tree):
    """A case is a `.md` file directly in `pass/` or `fail/`."""

    def _missing(self, positive: str, negative: str) -> list[str]:
        clauses = [(1, "a clause", positive, negative)]
        return make_clauses.missing("HEAD-001", clauses)

    def test_both_samples_present(self):
        self.sample("MKD-HEAD-001/pass/titled.md")
        self.sample("MKD-HEAD-001/fail/bare.md")
        self.assertEqual(self._missing("titled", "bare"), [])

    def test_no_folder_at_all(self):
        self.assertEqual(self._missing("titled", "bare"), [
            "MKD-HEAD-001/pass/titled.md", "MKD-HEAD-001/fail/bare.md",
        ])

    def test_a_sample_in_the_other_kind_of_folder(self):
        self.sample("MKD-HEAD-001/pass/titled.md")
        self.sample("MKD-HEAD-001/pass/bare.md")
        self.assertEqual(
            self._missing("titled", "bare"), ["MKD-HEAD-001/fail/bare.md"]
        )

    def test_a_file_with_another_suffix(self):
        self.sample("MKD-HEAD-001/pass/titled.txt")
        self.sample("MKD-HEAD-001/fail/bare.md")
        self.assertEqual(
            self._missing("titled", "bare"), ["MKD-HEAD-001/pass/titled.md"]
        )

    def test_a_name_in_another_letter_case(self):
        self.sample("MKD-HEAD-001/pass/Titled.md")
        self.sample("MKD-HEAD-001/fail/bare.MD")
        self.assertEqual(self._missing("titled", "bare"), [
            "MKD-HEAD-001/pass/titled.md", "MKD-HEAD-001/fail/bare.md",
        ])

    def test_a_case_that_names_a_nested_file(self):
        self.sample("MKD-HEAD-001/pass/nested/titled.md")
        self.sample("MKD-HEAD-001/fail/bare.md")
        self.assertEqual(
            self._missing("nested/titled", "bare"),
            ["MKD-HEAD-001/pass/nested/titled.md"],
        )

    def test_a_folder_named_like_a_sample(self):
        (self.golden / "MKD-HEAD-001" / "pass" / "titled.md").mkdir(
            parents=True
        )
        self.sample("MKD-HEAD-001/fail/bare.md")
        self.assertEqual(
            self._missing("titled", "bare"), ["MKD-HEAD-001/pass/titled.md"]
        )


class TheManifests(_Tree):
    """Every manifest is written, or none is."""

    def setUp(self):
        super().setUp()
        self.clauses("headings.py", [
            ("HEAD-001", 0, "a title", "titled", "bare"),
            ("HEAD-002", 0, "no jump", "steps", "jump"),
            ("HEAD-001", 0, "one title", "single", "double"),
        ])
        for name in ("pass/titled", "fail/bare", "pass/single", "fail/double"):
            self.sample(f"MKD-HEAD-001/{name}.md")
        self.sample("MKD-HEAD-002/pass/steps.md")

    def _run_tool(self) -> tuple[int, str]:
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = make_clauses.main()
        return code, errors.getvalue()

    def _manifests(self) -> dict[str, str]:
        return {
            path.parent.name: path.read_text(encoding="utf-8")
            for path in sorted(self.golden.glob("*/clauses.txt"))
        }

    def test_each_rule_gets_its_clauses_tab_separated(self):
        self.sample("MKD-HEAD-002/fail/jump.md")
        self.assertEqual(self._run_tool(), (0, ""))
        self.assertEqual(self._manifests(), {
            "MKD-HEAD-001": (
                "1\ta title\ttitled\tbare\n2\tone title\tsingle\tdouble\n"
            ),
            "MKD-HEAD-002": "1\tno jump\tsteps\tjump\n",
        })

    def test_one_missing_sample_stops_every_manifest(self):
        self.assertEqual(
            self._run_tool(),
            (1, "missing sample: MKD-HEAD-002/fail/jump.md\n"),
        )
        self.assertEqual(self._manifests(), {})
