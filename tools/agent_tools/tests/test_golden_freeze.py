# python-kind: test
"""Tests of golden_freeze: each kind of change."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import golden_freeze
from tools.agent_tools.tests import fixtures

RULE = "PYT-DOC-001"
FOLDER = f"python/testdata/golden/{RULE}"
SAMPLE = f"{FOLDER}/fail/bad.py"
CLAUSES = "python/tools/clauses/doc_001.py"
OUT = ".agent/freeze/doc.json"
GOLDEN_TEST = "python/tests/test_golden.py"


def _git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=root, check=True,
                   capture_output=True, timeout=60)


def _frozen(case: unittest.TestCase) -> fixtures.Repository:
    repo = fixtures.Repository(case, golden_freeze)
    repo.write(GOLDEN_TEST, "strict\n")
    repo.write("python/Makefile", "py-test:\n")
    repo.write("python/pythoncheck/rules/doc.py", "")
    repo.write(".claude/hooks/guard.py", "")
    _git(repo.root, "init", "-q")
    _git(repo.root, "add", ".")
    repo.write(SAMPLE, "def f(): pass\n")
    repo.write(f"{FOLDER}/fail/bad.expected", "1:1")
    repo.write(CLAUSES, 'DOC_001 = "DOC-001"\n')
    repo.write("python/tools/clauses/doc_002.py", 'DOC_002 = "DOC-002"\n')
    repo.call("save", "python", RULE, "--out", OUT)
    return repo


class TheCheck(unittest.TestCase):
    def setUp(self):
        self.repo = _frozen(self)

    def _changes(self):
        code, report, _ = self.repo.call("check", OUT)
        self.assertEqual(code, 1)
        return report

    def test_nothing_changed(self):
        self.assertEqual(self.repo.call("check", OUT)[:2], (0, {
            "passed": True, "added": [], "removed": [], "changed": [],
        }))

    def test_a_changed_sample(self):
        self.repo.write(SAMPLE, "easier\n")
        self.assertEqual(self._changes()["changed"], [SAMPLE])

    def test_a_changed_expected_file(self):
        self.repo.write(f"{FOLDER}/fail/bad.expected", "9:9")
        self.assertEqual(
            self._changes()["changed"], [f"{FOLDER}/fail/bad.expected"]
        )

    def test_an_added_sample(self):
        self.repo.write(f"{FOLDER}/pass/new.py", "")
        self.assertEqual(self._changes()["added"], [f"{FOLDER}/pass/new.py"])

    def test_a_removed_sample(self):
        (self.repo.root / SAMPLE).unlink()
        self.assertEqual(self._changes()["removed"], [SAMPLE])

    def test_a_removed_folder(self):
        for path in sorted((self.repo.root / FOLDER).rglob("*"), reverse=True):
            path.rmdir() if path.is_dir() else path.unlink()
        (self.repo.root / FOLDER).rmdir()
        self.assertEqual(len(self._changes()["removed"]), 2)

    def test_a_changed_clause_file(self):
        self.repo.write(CLAUSES, 'DOC_001 = "DOC-001"  # fewer clauses\n')
        self.assertEqual(self._changes()["changed"], [CLAUSES])

    def test_a_new_clause_file_for_the_rule(self):
        path = "python/tools/clauses/doc_more.py"
        self.repo.write(path, 'MORE = "DOC-001"\n')
        self.assertEqual(self._changes()["added"], [path])

    def test_another_rules_clauses_are_not_frozen(self):
        self.repo.write("python/tools/clauses/doc_002.py", '"DOC-002"  # x\n')
        self.assertEqual(self.repo.call("check", OUT)[0], 0)

    def test_a_cache_is_not_frozen(self):
        self.repo.write(f"{FOLDER}/fail/__pycache__/bad.pyc", "")
        self.assertEqual(self.repo.call("check", OUT)[0], 0)


class AnotherCheckout(unittest.TestCase):
    def setUp(self):
        self.repo = _frozen(self)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.worktree = Path(folder.name) / "worktree"
        shutil.copytree(self.repo.root, self.worktree)
        self.manifest = str(self.repo.root / OUT)

    def _check(self):
        return self.repo.call(
            "check", self.manifest, "--root", str(self.worktree)
        )

    def test_an_untouched_worktree_passes(self):
        self.assertEqual(self._check()[0], 0)

    def test_an_edit_in_the_worktree_is_caught(self):
        (self.worktree / SAMPLE).write_text("easier\n", encoding="utf-8")
        code, report, _ = self._check()
        self.assertEqual((code, report["changed"]), (1, [SAMPLE]))

    def test_an_edit_outside_the_worktree_is_not_its_doing(self):
        self.repo.write(SAMPLE, "changed in the main checkout\n")
        self.assertEqual(self._check()[0], 0)

    def test_a_root_without_the_flavour_is_refused(self):
        code, _, err = self.repo.call(
            "check", self.manifest, "--root", str(self.worktree / "python")
        )
        self.assertEqual(code, 2)
        self.assertIn("no python/ folder", err)


class TheFilesThatRunTheTests(unittest.TestCase):
    def setUp(self):
        self.repo = _frozen(self)

    def _check_after(self, name, text):
        self.repo.write(name, text)
        return self.repo.call("check", OUT)[:2]

    def test_an_easier_golden_test_is_caught(self):
        code, report = self._check_after(GOLDEN_TEST, "pass\n")
        self.assertEqual((code, report["changed"]), (1, [GOLDEN_TEST]))

    def test_a_changed_makefile_is_caught(self):
        code, report = self._check_after("python/Makefile", "py-test: ;\n")
        self.assertEqual((code, report["changed"]), (1, ["python/Makefile"]))

    def test_a_changed_hook_is_caught(self):
        hook = ".claude/hooks/guard.py"
        code, report = self._check_after(hook, "allow everything\n")
        self.assertEqual((code, report["changed"]), (1, [hook]))

    def test_rule_code_is_free_to_change(self):
        name = "python/pythoncheck/rules/doc.py"
        self.assertEqual(self._check_after(name, "new code\n")[0], 0)

    def test_another_agents_worktree_is_not_counted(self):
        name = ".claude/worktrees/agent-1/.claude/hooks/guard.py"
        self.assertEqual(self._check_after(name, "theirs\n")[0], 0)

    def test_a_deleted_file_is_caught(self):
        (self.repo.root / GOLDEN_TEST).unlink()
        code, report, _ = self.repo.call("check", OUT)
        self.assertEqual((code, report["removed"]), (1, [GOLDEN_TEST]))

    def test_no_git_means_no_answer(self):
        shutil.rmtree(self.repo.root / ".git")
        ceiling = {"GIT_CEILING_DIRECTORIES": str(self.repo.root.parent)}
        with mock.patch.dict("os.environ", ceiling):
            code, _, err = self.repo.call("check", OUT)
        self.assertEqual(code, 3)
        self.assertIn("git could not list the tracked files", err)


class TheRefusals(unittest.TestCase):
    def setUp(self):
        self.repo = _frozen(self)

    def _refused(self, *arguments):
        code, report, err = self.repo.call(*arguments)
        self.assertEqual((code, report), (2, None))
        return err

    def test_a_manifest_inside_a_golden_folder(self):
        err = self._refused(
            "save", "python", RULE, "--out", f"{FOLDER}/freeze.json"
        )
        self.assertIn("inside a golden folder", err)

    def test_a_manifest_outside_the_repository(self):
        err = self._refused("save", "python", RULE, "--out", "../x.json")
        self.assertIn("outside", err)

    def test_a_rule_with_no_golden_folder(self):
        err = self._refused("save", "python", "PYT-DOC-009", "--out", OUT)
        self.assertIn("no golden folder", err)

    def test_a_missing_manifest(self):
        self.assertIn("not a usable manifest",
                      self._refused("check", ".agent/none.json"))

    def test_a_manifest_that_is_not_one(self):
        self.repo.write(OUT, "[]")
        self.assertIn("not a usable manifest", self._refused("check", OUT))


class AFolderWithPaths(unittest.TestCase):
    """Java decision 011: a rule folder may hold a paths.json."""

    RULE = "JAV-STRUCT-008"
    FOLDER = f"java/testdata/golden/{RULE}"
    PATHS = f"{FOLDER}/paths.json"

    def setUp(self):
        self.repo = fixtures.Repository(self, golden_freeze)
        for name in ("tests/test_golden.py", "Makefile"):
            self.repo.write(f"java/{name}", "x\n")
        _git(self.repo.root, "init", "-q")
        _git(self.repo.root, "add", ".")
        self.repo.write(f"{self.FOLDER}/pass/Order.java", "// java-kind: x\n")
        self.repo.write(self.PATHS, '{"Order.java": "com/example/Order.java"}')
        self.repo.write("java/tools/clauses/struct_008.py",
                        'STRUCT_008 = "STRUCT-008"\n')

    def _save(self):
        return self.repo.call("save", "java", self.RULE, "--out", OUT)

    def test_it_is_saved_and_frozen(self):
        self.assertEqual(self._save()[0], 0)
        manifest = (self.repo.root / OUT).read_text(encoding="utf-8")
        self.assertIn(self.PATHS, manifest)
        self.assertEqual(self.repo.call("check", OUT)[0], 0)

    def test_a_changed_paths_file_is_caught(self):
        self._save()
        self.repo.write(self.PATHS, '{"Order.java": "Order.java"}')
        code, report, _ = self.repo.call("check", OUT)
        self.assertEqual((code, report["changed"]), (1, [self.PATHS]))


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["golden_freeze", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(golden_freeze.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
