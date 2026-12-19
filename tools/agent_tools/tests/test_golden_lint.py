# python-kind: test
"""Tests of golden_lint."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import golden_lint
from tools.agent_tools.tests import fixtures

RULE = "PYT-DOC-001"
FOLDER = f"python/testdata/golden/{RULE}"
KIND = "# python-kind: library\n"
MANIFEST = "DOC-001.c1\tA function has a docstring.\tgood\tbad\n"


def _rule_folder(case: unittest.TestCase) -> fixtures.Repository:
    repo = fixtures.Repository(case, golden_lint)
    repo.write(f"{FOLDER}/clauses.txt", MANIFEST)
    repo.write(f"{FOLDER}/pass/good.py", KIND)
    repo.write(f"{FOLDER}/pass/good.expected", "")
    repo.write(f"{FOLDER}/fail/bad.py", KIND + "def f(): pass\n")
    repo.write(f"{FOLDER}/fail/bad.expected", "2:1")
    return repo


def _problems(repo: fixtures.Repository) -> list[str]:
    return repo.call("python", RULE)[1]["rules"][0]["problems"]


class AnotherCheckout(unittest.TestCase):
    def test_root_is_where_the_samples_are_read(self):
        repo = _rule_folder(self)
        with tempfile.TemporaryDirectory() as folder:
            tree = Path(folder) / "worktree"
            shutil.copytree(repo.root / "python", tree / "python")
            (tree / FOLDER / "clauses.txt").unlink()
            code, report, _ = repo.call("python", RULE, "--root", str(tree))
        self.assertEqual(code, 1)
        self.assertEqual(report["rules"][0]["problems"], ["no clauses.txt"])
        self.assertEqual(_problems(repo), [])


class TheClauses(unittest.TestCase):
    def setUp(self):
        self.repo = _rule_folder(self)

    def test_well_formed_samples_pass(self):
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 0)
        self.assertEqual(
            report, {"passed": True, "rules": [{"rule": RULE, "problems": []}]}
        )

    def test_a_problem_is_exit_one(self):
        (self.repo.root / FOLDER / "clauses.txt").unlink()
        code = self.repo.call("python", RULE)[0]
        self.assertEqual(code, 1)
        self.assertEqual(_problems(self.repo), ["no clauses.txt"])

    def test_a_clause_line_with_the_wrong_fields(self):
        self.repo.write(f"{FOLDER}/clauses.txt", MANIFEST + "just text\n")
        self.assertEqual(
            _problems(self.repo), ["clauses.txt: not four fields: just text"]
        )

    def test_a_sample_a_clause_names_is_missing(self):
        (self.repo.root / FOLDER / "fail" / "bad.py").unlink()
        self.assertEqual(
            _problems(self.repo), ["fail/bad: named by a clause but missing"]
        )

    def test_a_sample_that_belongs_to_no_clause(self):
        self.repo.write(f"{FOLDER}/pass/stray.py", KIND)
        self.repo.write(f"{FOLDER}/pass/stray.expected", "")
        self.assertEqual(
            _problems(self.repo), ["pass/stray: belongs to no clause"]
        )

class TheExpectedFiles(unittest.TestCase):
    def setUp(self):
        self.repo = _rule_folder(self)

    def test_a_missing_expected_file(self):
        (self.repo.root / FOLDER / "fail" / "bad.expected").unlink()
        self.assertEqual(
            _problems(self.repo),
            ["fail/bad.py: no .expected file"],
        )

    def test_a_passing_sample_that_records_a_finding(self):
        self.repo.write(f"{FOLDER}/pass/good.expected", "1:1")
        self.assertEqual(
            _problems(self.repo),
            ["pass/good.py: .expected must record nothing"],
        )

    def test_a_failing_sample_that_records_nothing(self):
        self.repo.write(f"{FOLDER}/fail/bad.expected", "")
        self.assertEqual(
            _problems(self.repo),
            ["fail/bad.py: .expected must record at least one finding"],
        )

    def test_a_position_in_the_wrong_form(self):
        self.repo.write(f"{FOLDER}/fail/bad.expected", "line2")
        self.assertEqual(
            _problems(self.repo), ["fail/bad.py: line2 is not line:column"]
        )

    def test_a_position_after_the_last_line(self):
        self.repo.write(f"{FOLDER}/fail/bad.expected", "9:1")
        self.assertEqual(
            _problems(self.repo), ["fail/bad.py: 9:1 is after the last line"]
        )

    def test_a_position_after_the_end_of_its_line(self):
        self.repo.write(f"{FOLDER}/fail/bad.expected", "2:99")
        self.assertEqual(
            _problems(self.repo),
            ["fail/bad.py: 2:99 is after the end of its line"],
        )

    def test_an_empty_file_has_a_first_position(self):
        self.repo.write(f"{FOLDER}/fail/bad.py", "")
        self.repo.write(f"{FOLDER}/fail/bad.expected", "1:1")
        self.assertEqual(_problems(self.repo), [])

    def test_a_flavour_with_no_recorded_positions(self):
        folder = "docker/testdata/golden/DKF-BASE-001"
        self.repo.write(f"{folder}/clauses.txt", MANIFEST)
        self.repo.write(f"{folder}/pass/good.Dockerfile", "FROM x\n")
        self.repo.write(f"{folder}/fail/bad.Dockerfile", "FROM y\n")
        self.assertEqual(self.repo.call("dockerfile", "DKF-BASE-001")[0], 0)

    def test_another_flavours_rule_is_refused(self):
        code, report, err = self.repo.call("python", "CMP-DOC-001")
        self.assertEqual((code, report), (2, None))
        self.assertIn("not a python rule identifier", err)

    def test_an_identifier_that_is_a_path_is_refused(self):
        self.assertEqual(self.repo.call("python", "PYT-../../x")[0], 2)


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["golden_lint", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(golden_lint.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
