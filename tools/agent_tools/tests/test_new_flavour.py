# python-kind: test
"""Tests of new_flavour."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from tools.agent_tools import (
    common,
    golden_lint,
    golden_one,
    mutate,
    new_flavour,
    rule_skeleton,
)
from tools.agent_tools.tests import fixtures

REPOSITORY = Path(__file__).resolve().parents[3]
FLAVOURS = "tools/agent_tools/flavours.json"
NEW = "toy"
RECORD = {
    "folder": "toy", "interpreter": "python3.12",
    "kind_pattern": "# toy-kind:", "package": "toycheck",
    "plugin": "toy-standard", "release_workflow": "toy-release.yml",
    "rule_prefix": "TOY-", "rule_scope_keys": ["profiles"],
    "sample_suffixes": [".toy"], "tag_prefix": "toy-v",
    "test_workflow": "toy-test.yml", "positions": True, "title": "Toy",
}
RULE = "TOY-LAY-001"
ENCODING = "utf-8"
MAKEFILE = "toy/Makefile"
BODY = (
    '        found = "bad" in source.text\n'
    '        finding = base.Finding(1, 1, "the word bad")\n'
    "        return base.Outcome(True, (finding,) if found else ())\n"
)


def _records() -> str:
    records = json.loads((REPOSITORY / FLAVOURS).read_text(encoding=ENCODING))
    return json.dumps({**records, NEW: RECORD})


def _repository(case: unittest.TestCase) -> fixtures.Repository:
    # A copy of what new_flavour reads: the records and Python's files.
    repo = fixtures.Repository(case, new_flavour)
    repo.write(FLAVOURS, _records())
    for part in ("pythoncheck", "tools", "plugin", "tests"):
        shutil.copytree(
            REPOSITORY / "python" / part, repo.root / "python" / part,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    repo.write("toy/docs/toy-standard.md", "# The Toy standard\n")
    return repo


def _read(repo: fixtures.Repository, name: str) -> str:
    return (repo.root / name).read_text(encoding=ENCODING)


def _files(root: Path) -> list[str]:
    return sorted(str(path) for path in root.rglob("*") if path.is_file())


class TheDryRun(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        self.before = _files(self.repo.root)
        self.code, self.report, _ = self.repo.call(NEW)

    def test_it_lists_the_files_and_writes_nothing(self):
        self.assertEqual(self.code, 0)
        self.assertIn(MAKEFILE, self.report["files"])
        self.assertIn(".github/workflows/toy-test.yml", self.report["files"])
        self.assertFalse(self.report["applied"])
        self.assertEqual(_files(self.repo.root), self.before)

    def test_it_names_the_next_command(self):
        self.assertIn("touchpoints --like python --new toy",
                      self.report["next"])

    def test_it_lists_the_leftovers(self):
        named = {entry["file"] for entry in self.report["leftovers"]}
        self.assertIn("toy/toycheck/cli.py", named)


class AFileThatDoesNotNameTheSource(unittest.TestCase):
    def test_it_is_not_a_leftover(self):
        repo = _repository(self)
        repo.write("python/pythoncheck/exits.py", "EXIT = 0\n")
        report = repo.call(NEW)[1]
        named = {entry["file"] for entry in report["leftovers"]}
        self.assertNotIn("toy/toycheck/exits.py", named)


class TheFiles(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        self.code, self.report, _ = self.repo.call(NEW, "--apply")

    def _text(self, name: str) -> str:
        return (self.repo.root / name).read_text(encoding=ENCODING)

    def test_a_copied_file_has_the_new_names(self):
        text = self._text("toy/toycheck/orchestrator.py")
        self.assertIn("from toycheck import", text)
        self.assertNotIn("pythoncheck", text)

    def test_the_rule_prefix_is_renamed(self):
        text = self._text("toy/toycheck/catalogue.py")
        self.assertNotIn("PYT-", text)
        self.assertIn("TOY-", text)

    def test_no_placeholder_is_left(self):
        for name in self.report["files"]:
            with self.subTest(file=name):
                self.assertNotIn("@@", self._text(name))

    def test_the_suffix_is_the_new_flavours(self):
        text = self._text("toy/tests/test_golden.py")
        self.assertIn('SUFFIX = ".toy"', text)

    def test_nothing_is_written_outside_the_folder_and_the_workflows(self):
        for name in self.report["files"]:
            with self.subTest(file=name):
                self.assertTrue(
                    name.startswith(("toy/", ".github/workflows/toy-"))
                )


class TheRenaming(unittest.TestCase):
    def test_a_name_inside_a_longer_word_is_left_alone(self):
        text = "python-v python-version xpython-v python_v"
        self.assertEqual(
            new_flavour._replace(text, "python-v", "toy-v"),
            "toy-v python-version xpython-v python_v",
        )

    def test_a_prefix_that_ends_in_a_dash_is_replaced_before_a_word(self):
        self.assertEqual(
            new_flavour._replace("PYT-DOC", "PYT-", "TOY-"), "TOY-DOC"
        )


class TheRefusals(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def _refused(self, *arguments: str) -> str:
        before = _files(self.repo.root)
        code, report, messages = self.repo.call(*arguments, "--apply")
        self.assertEqual((code, report), (2, None))
        self.assertEqual(_files(self.repo.root), before)
        return messages

    def test_a_flavour_with_no_record(self):
        self.assertIn("no record", self._refused("cobol"))

    def test_a_source_with_no_list_of_files(self):
        self.assertIn("no list", self._refused(NEW, "--from", "bash"))

    def test_a_folder_that_holds_more_than_docs(self):
        self.repo.write("toy/notes.txt", "earlier attempt\n")
        self.assertIn("holds notes.txt", self._refused(NEW))

    def test_a_file_that_already_exists(self):
        self.repo.write(".github/workflows/toy-test.yml", "mine\n")
        self.assertIn("already exists", self._refused(NEW))

    def test_a_source_file_that_does_not_exist(self):
        (self.repo.root / "python" / "pythoncheck" / "cli.py").unlink()
        self.assertIn("does not exist", self._refused(NEW))

    def test_a_folder_outside_the_repository(self):
        record = {**RECORD, "folder": "../toy"}
        self.repo.write(FLAVOURS, json.dumps({
            **json.loads(_records()), NEW: record,
        }))
        with mock.patch.object(Path, "exists", return_value=False):
            code, _, messages = self.repo.call(NEW)
        self.assertEqual(code, 2)
        self.assertIn("outside", messages)


class AFolderThatIsNotThereYet(unittest.TestCase):
    def test_it_is_made(self):
        repo = _repository(self)
        shutil.rmtree(repo.root / "toy")
        code = repo.call(NEW, "--apply")[0]
        self.assertEqual(code, 0)
        self.assertTrue((repo.root / MAKEFILE).is_file())


class TheReleaseStage(unittest.TestCase):
    """The plugin, release tests and release Makefile targets."""

    def setUp(self):
        self.repo = _repository(self)
        self.repo.call(NEW, "--apply")

    def _stage(self, *more: str):
        return self.repo.call(NEW, "--stage", "release", *more)

    def test_the_skeleton_has_what_the_release_tools_import(self):
        common_tool = self.repo.root / "toy/tools/release_common.py"
        self.assertTrue(common_tool.is_file())
        self.assertFalse((self.repo.root / "toy/plugin/bin").exists())
        self.assertNotIn("release-check", _read(self.repo, MAKEFILE))

    def test_a_dry_run_lists_and_writes_nothing(self):
        before = _files(self.repo.root)
        code, report, _ = self._stage()
        self.assertEqual((code, report["stage"]), (0, "release"))
        self.assertIn("toy/plugin/bin/check.py", report["files"])
        self.assertIn("toy/plugin/skills/toy-check/SKILL.md", report["files"])
        self.assertEqual(report["added_to"], [MAKEFILE])
        self.assertEqual(_files(self.repo.root), before)

    def test_the_files_have_the_new_names(self):
        self._stage("--apply")
        text = _read(self.repo, "toy/plugin/skills/toy-standard/SKILL.md")
        self.assertNotIn("pythoncheck", text)
        self.assertIn("toy", text)
        self.assertTrue((self.repo.root / "toy/tests/test_build.py").is_file())

    def test_the_makefile_gains_the_release_targets(self):
        before = _read(self.repo, MAKEFILE)
        self._stage("--apply")
        text = _read(self.repo, MAKEFILE)
        self.assertTrue(text.startswith(before))
        for target in ("release-check:", "py-release:", "bump:", "versions:",
                       "release:", "ship-release:", "plugin-build:",
                       "plugin-install:", "py-docs:", "py-docs-check:"):
            with self.subTest(target=target):
                self.assertIn(f"\n{target}", text)
        self.assertIn("--flavour toy --version", text)
        self.assertIn("--tag $(TAG)", text)
        self.assertIn("TAG=toy-v1.0.0", text)

    def test_it_runs_once(self):
        self._stage("--apply")
        code, _, err = self._stage("--apply")
        self.assertEqual(code, 2)
        self.assertIn("already exists", err)

    def test_the_makefile_alone_is_not_added_to_twice(self):
        self._stage("--apply")
        for name in ("toy/plugin", "toy/tests/test_build.py"):
            path = self.repo.root / name
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        tests = (self.repo.root / "toy" / "tests")
        for name in ("test_plugin", "test_plugin_install", "test_release_run",
                     "test_release_tools", "test_standard_docs"):
            (tests / f"{name}.py").unlink()
        code, _, err = self._stage("--apply")
        self.assertEqual(code, 2)
        self.assertIn("already has what the release stage adds", err)

    def test_no_makefile_to_add_to(self):
        (self.repo.root / MAKEFILE).unlink()
        code, _, err = self._stage()
        self.assertEqual(code, 2)
        self.assertIn("does not exist", err)

    def test_the_makefile_parses_with_every_target(self):
        self._stage("--apply")
        done = subprocess.run(
            ["make", "-n", "-C", str(self.repo.root / NEW), "py-release",
             "versions", "release", "ship-release", "plugin-install"],
            capture_output=True, text=True, check=False, timeout=60,
        )
        self.assertEqual(done.returncode, 0, done.stderr)


class AScratchFlavour(unittest.TestCase):
    """A flavour that is not recorded, written to another folder."""

    def test_it_is_written_under_the_out_folder(self):
        repo = _repository(self)
        records = repo.root / "records.json"
        records.write_text(_records(), encoding=ENCODING)
        out = repo.root / "elsewhere"
        out.mkdir()
        code, report, _ = repo.call(
            NEW, "--apply", "--out", str(out), "--records", str(records)
        )
        self.assertEqual(code, 0)
        self.assertTrue((out / MAKEFILE).is_file())
        self.assertFalse((repo.root / "toy" / "Makefile").exists())
        self.assertIn(MAKEFILE, report["files"])


class TheScript(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        argv = ["new_flavour", "--help"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as raised,
        ):
            runpy.run_path(new_flavour.__file__, run_name="__main__")
        self.assertEqual(raised.exception.code, 0)


@unittest.skipUnless(
    shutil.which("python3.12") or os.environ.get("CI"),
    "python3.12 is not installed",
)
class TheSkeletonRuns(unittest.TestCase):
    """The skeleton's tests pass, before and after its first rule."""

    def setUp(self):
        self.repo = _repository(self)
        code = self.repo.call(NEW, "--apply")[0]
        self.assertEqual(code, 0)
        self.folder = self.repo.root / NEW

    def _make(self, target: str) -> None:
        done = subprocess.run(
            ["make", "-s", target], cwd=self.folder, capture_output=True,
            text=True, check=False, timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def _add_rule(self) -> None:
        row = {
            "id": RULE, "family": "LAY", "stage": 1, "principles": ["P3"],
            "text": "A line.", "why": "A reason.", "fix": "A fix.",
            "profiles": ["S", "L", "T"],
        }
        path = self.folder / "toycheck" / "data" / "rules.json"
        data = json.loads(path.read_text(encoding=ENCODING))
        text = json.dumps({**data, "rules": [row]})
        path.write_text(text, encoding=ENCODING)
        self.repo.write("toy/docs/rules-approved.json", text)
        golden = f"toy/testdata/golden/{RULE}"
        self.repo.write(f"{golden}/pass/a.toy", "good\n")
        self.repo.write(f"{golden}/pass/a.expected", "")
        self.repo.write(f"{golden}/fail/a.toy", "bad\n")
        self.repo.write(f"{golden}/fail/a.expected", "1:1\n")
        self.repo.write(
            "toy/tools/clauses/lay.py",
            'CLAUSES = [("LAY-001", 0, "a line", "a", "a")]\n',
        )

    def test_the_empty_skeleton_passes_its_gates(self):
        for target in ("py-test", "py-complexity", "py-build"):
            with self.subTest(target=target):
                self._make(target)

    def _tool(self, tool, *arguments: str) -> int:
        flavour = common.Flavour(
            NEW, NEW, "toycheck", "python3.12", "TOY-", ".toy", True,
            ("profiles",),
        )
        with (
            mock.patch.object(tool, "ROOT", self.repo.root),
            mock.patch.object(
                common, "load_flavours", return_value={NEW: flavour}
            ),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            code = tool.main(list(arguments))
        self.assertNotIn(code, (2, 3), err.getvalue())
        return code

    def test_the_rule_loop_fits_it(self):
        self._add_rule()
        self._make("py-clauses")
        code = self._tool(
            rule_skeleton,
            NEW, RULE, "--base", "Rule", "--module", "layout", "--apply",
        )
        self.assertEqual(code, 0)
        path = self.folder / "toycheck" / "rules" / "layout.py"
        text = path.read_text(encoding=ENCODING)
        stub = "        return base.Outcome()\n"
        self.assertIn(stub, text)
        path.write_text(text.replace(stub, BODY), encoding=ENCODING)
        self._make("py-test")
        self.assertEqual(self._tool(golden_lint, NEW, RULE), 0)
        self.assertEqual(self._tool(golden_one, NEW, RULE), 0)
        # A break may survive two samples: what matters is that mutate
        # can read and run this flavour.
        self.assertIn(self._tool(mutate, NEW, RULE), (0, 1))
