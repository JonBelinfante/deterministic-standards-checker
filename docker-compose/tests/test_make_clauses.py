# python-kind: test
"""The clause manifests (P0-3; test strategy section 1).

The committed clauses.txt files are what the tool writes, and the tool
refuses a clause with a missing sample and a sample that proves no
clause.
"""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from tools import make_clauses

ROOT = Path(__file__).resolve().parent.parent


class TheManifests(unittest.TestCase):
    def test_the_repository_has_no_problems(self):
        _, problems = make_clauses.render()
        self.assertEqual(problems, [])

    def test_the_committed_manifests_match_the_tool(self):
        manifests, _ = make_clauses.render()
        for path, text in manifests.items():
            with self.subTest(path=Path(path).relative_to(ROOT).as_posix()):
                self.assertEqual(Path(path).read_text(encoding="utf-8"), text)

    def test_every_rule_has_a_manifest_and_every_clause_has_two_samples(self):
        manifests, _ = make_clauses.render()
        self.assertEqual(len(manifests), 43)
        for text in manifests.values():
            for line in text.splitlines():
                self.assertEqual(len(line.split("\t")), 4)


class TheRefusals(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._dir.name)
        clauses = self.tmp / "clauses"
        clauses.mkdir()
        (clauses / "v1.py").write_text(
            'CLAUSES = [("STRUCT-001", 0, "A clause.", "good", "bad")]\n',
            encoding="utf-8"
        )
        self.golden = self.tmp / "golden"

    def tearDown(self):
        self._dir.cleanup()

    def sample(self, kind, name):
        folder = self.golden / "CMP-STRUCT-001" / kind
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (name + ".yaml")).write_text("x: 1\n", encoding="utf-8")

    def test_a_missing_sample_is_a_problem(self):
        self.sample("pass", "good")
        _, problems = make_clauses.render(self.golden, self.tmp / "clauses")
        self.assertEqual(len(problems), 1)
        self.assertIn("no fail sample called bad", problems[0])

    def test_a_sample_that_proves_no_clause_is_a_problem(self):
        self.sample("pass", "good")
        self.sample("fail", "bad")
        self.sample("fail", "orphan")
        _, problems = make_clauses.render(self.golden, self.tmp / "clauses")
        self.assertEqual(
            problems, ["STRUCT-001: the fail sample orphan proves no clause"]
        )

    def test_complete_samples_give_no_problem(self):
        self.sample("pass", "good")
        self.sample("fail", "bad")
        manifests, problems = make_clauses.render(
            self.golden, self.tmp / "clauses"
        )
        self.assertEqual(problems, [])
        [text] = manifests.values()
        self.assertEqual(text, "STRUCT-001.c1\tA clause.\tgood\tbad\n")
