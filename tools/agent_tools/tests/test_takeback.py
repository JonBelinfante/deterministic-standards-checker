# python-kind: test
"""Tests of takeback, on a real git repository and worktree."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, roles, takeback

ENCODING = "utf-8"
TASK = "R-1"
ROLE = "rule-implementer"
PLAN = "docs/plan.md"
TRAILER = "Co-Authored-By: Someone <someone@example.com>"
PASSED = [{"gate": "test", "ran": True, "passed": True}]
PLAN_TEXT = "# Plan\n\n## Status\n\n| ID | Done |\n|---|---|\n"
REPORT = {
    "task": TASK, "files_changed": ["src/new.py", "src/old.txt"],
    "gates": [], "readings": [], "raised": [], "rules": [],
}
LOG = [
    {"ok": True, "command": "python3 -B -m tools.agent_tools.rules_lint x"},
    {"ok": True, "command": "python3 -B -m tools.agent_tools.golden_one x R"},
    {"ok": True, "command": "python3 -B -m tools.agent_tools.gate x test"},
    {"ok": True, "command": "python3 -B -m tools.agent_tools.mutate x R"},
    {"ok": True, "command": "python3 -B -m tools.agent_tools.report_check "
                            "rule-implementer --write R-1"},
]
GIT_ENV = {
    "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com",
}


def _git(where: Path, *argv: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(where), *argv], capture_output=True, text=True,
        check=True, timeout=60,
    )
    return done.stdout


class _Repo(unittest.TestCase):
    """A repository with one worktree that an agent changed."""

    def setUp(self):
        environment = mock.patch.dict(os.environ, GIT_ENV)
        environment.start()
        self.addCleanup(environment.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "main"
        self.root.mkdir()
        _git(self.root, "init", "-q", "-b", "main")
        self.write(self.root, ".gitignore", ".agent/\n.claude/worktrees/\n")
        self.write(self.root, "src/old.txt", "one\ntwo\nthree\nfour\nfive\n")
        self.write(self.root, "src/other.txt", "other\n")
        self.write(self.root, PLAN, PLAN_TEXT)
        _git(self.root, "add", "--all")
        _git(self.root, "commit", "-q", "-m", "start")
        self.tree = self.root / ".claude" / "worktrees" / "agent-x1"
        _git(self.root, "worktree", "add", "-q", "-b", "wt-x1",
             str(self.tree))
        self.gates = mock.patch.object(
            takeback, "run_gates", return_value=(0, PASSED)
        )
        self.run_gates = self.gates.start()
        self.addCleanup(self.gates.stop)

    def read(self, path: Path) -> str:
        return path.read_text(encoding=ENCODING)

    def write(self, base: Path, name: str, text: str) -> None:
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding=ENCODING)

    def agent_works(self, report=None, log=LOG):
        self.write(self.tree, "src/new.py", "new\n")
        self.write(self.tree, "src/old.txt", "one\ntwo\nTHREE\nfour\nfive\n")
        text = json.dumps(report or REPORT)
        self.write(self.tree, f".agent/reports/{TASK}.json", text)
        lines = "".join(json.dumps(entry) + "\n" for entry in log)
        self.write(self.tree, ".agent/progress/tools.log", lines)

    def call(self, *more: str, task: str = TASK, root: Path | None = None):
        argv = [task, "--role", ROLE, "--flavour", "markdown",
                "--agent", "x1", *more]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = takeback.main(argv, root=root or self.root)
        answer = json.loads(out.getvalue()) if out.getvalue() else None
        return code, answer, err.getvalue()


class TakingBack(_Repo):
    """A finished agent's work comes back."""

    def test_the_files_come_back_and_the_task_is_marked_done(self):
        self.agent_works()
        code, answer, _ = self.call("--plan", PLAN, "--tokens", "1234")
        self.assertEqual(code, 0)
        self.assertEqual(answer["files"], ["src/new.py", "src/old.txt"])
        self.assertEqual(self.read(self.root / "src/new.py"), "new\n")
        self.assertIn("THREE", self.read(self.root / "src/old.txt"))
        plan = (self.root / PLAN).read_text(encoding=ENCODING)
        self.assertRegex(plan, rf"\| {TASK} \| \d+ \w+ \d{{4}} \|\n$")

    def test_the_run_is_added_to_the_metrics(self):
        self.agent_works()
        self.call("--tokens", "1234", "--rework", "1")
        lines = self.read(self.root / ".agent/metrics.jsonl").splitlines()
        record = json.loads(lines[0])
        self.assertEqual(
            (record["task"], record["role"], record["tokens"],
             record["rework"], record["files"]),
            (TASK, ROLE, 1234, 1, 2),
        )
        self.assertEqual(record["gates"], [{"gate": "test", "passed": True}])

    def test_the_gates_are_the_roles_by_default_and_run_twice(self):
        self.agent_works()
        self.call()
        wanted = list(roles.get(ROLE).gates)
        calls = [call.args for call in self.run_gates.call_args_list]
        self.assertEqual(calls, [
            ("markdown", wanted, self.tree), ("markdown", wanted, None),
        ])

    def test_a_gate_given_replaces_the_roles(self):
        self.agent_works()
        self.call("--gate", "build")
        self.assertEqual(self.run_gates.call_args_list[0].args[1], ["build"])

    def test_every_flavour_is_passed_through(self):
        for name in common.load_flavours():
            self.run_gates.reset_mock()
            self.agent_works()
            argv = [TASK, "--role", ROLE, "--flavour", name, "--agent", "x1"]
            with (
                self.subTest(flavour=name),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(takeback.main(argv, root=self.root), 0)
            self.assertEqual(self.run_gates.call_args.args[0], name)

    def test_the_checkpoint_commit_has_the_trailer(self):
        self.agent_works()
        code = self.call("--plan", PLAN, "--commit", "--trailer", TRAILER)[0]
        self.assertEqual(code, 0)
        message = _git(self.root, "log", "-1", "--format=%B")
        self.assertTrue(message.startswith(f"markdown: {TASK}\n"))
        self.assertIn(TRAILER, message)
        shown = _git(self.root, "show", "--stat", "--format=", "HEAD")
        self.assertIn("src/new.py", shown)
        self.assertIn(PLAN, shown)
        self.assertNotIn(".agent", shown)

    def test_a_file_the_agent_deleted_is_deleted(self):
        self.agent_works()
        (self.tree / "src/other.txt").unlink()
        report = {**REPORT, "files_changed": [*REPORT["files_changed"],
                                              "src/other.txt"]}
        self.write(self.tree, f".agent/reports/{TASK}.json",
                   json.dumps(report))
        self.assertEqual(self.call()[0], 0)
        self.assertFalse((self.root / "src/other.txt").exists())

    def test_a_file_the_agent_renamed(self):
        _git(self.tree, "mv", "src/other.txt", "src/moved.txt")
        self.write(self.tree, f".agent/reports/{TASK}.json", json.dumps(
            {**REPORT, "files_changed": ["src/moved.txt", "src/other.txt"]}))
        self.assertEqual(self.call("--skip-tool-check")[0], 0)
        self.assertTrue((self.root / "src/moved.txt").is_file())
        self.assertFalse((self.root / "src/other.txt").exists())

    def test_the_report_may_be_given_by_path(self):
        self.agent_works()
        (self.tree / f".agent/reports/{TASK}.json").unlink()
        self.write(self.root, "r.json", json.dumps(REPORT))
        given = str(self.root / "r.json")
        self.assertEqual(self.call("--report", given)[0], 0)


class Refusing(_Repo):
    """What stops a take-back, with nothing copied."""

    def _nothing_copied(self):
        self.assertFalse((self.root / "src/new.py").exists())
        self.assertNotIn("THREE", self.read(self.root / "src/old.txt"))

    def test_a_report_of_the_wrong_form(self):
        self.agent_works(report={"task": TASK})
        code, answer, _ = self.call()
        self.assertEqual(code, 1)
        self.assertIn("$.files_changed: missing", answer["problems"])
        self._nothing_copied()

    def test_a_report_for_another_task(self):
        self.agent_works(report={**REPORT, "task": "R-9"})
        answer = self.call()[1]
        self.assertEqual(
            answer["problems"], ["the report is for R-9, not R-1"]
        )

    def test_a_report_that_is_not_json(self):
        self.agent_works()
        self.write(self.tree, f".agent/reports/{TASK}.json", "{")
        self.assertEqual(self.call()[0], 1)

    def test_a_file_that_is_not_in_the_report(self):
        self.agent_works()
        self.write(self.tree, "src/sneaky.py", "x\n")
        answer = self.call()[1]
        self.assertEqual(
            answer["problems"],
            ["changed but not in the report: src/sneaky.py"],
        )
        self._nothing_copied()

    def test_a_required_tool_that_was_not_run(self):
        self.agent_works(log=[*LOG[:2], *LOG[3:]])
        code, answer, _ = self.call()
        self.assertEqual(code, 1)
        self.assertEqual(answer["problems"], [
            "required tool not run, or it failed: gate"
        ])
        self._nothing_copied()

    def test_a_required_tool_that_failed(self):
        self.agent_works(log=[*LOG[:2], {**LOG[2], "ok": False}, *LOG[3:]])
        self.assertEqual(self.call()[0], 1)

    def test_no_log_at_all(self):
        self.agent_works(log=[])
        (self.tree / ".agent/progress/tools.log").unlink()
        self.assertEqual(self.call()[0], 1)

    def test_the_tool_check_can_be_skipped_for_an_old_worktree(self):
        self.agent_works(log=[])
        self.assertEqual(self.call("--skip-tool-check")[0], 0)

    def test_gates_that_fail_in_the_worktree(self):
        self.agent_works()
        self.run_gates.return_value = (1, [{"gate": "test", "passed": False}])
        code, answer, _ = self.call()
        self.assertEqual(code, 1)
        self.assertEqual(answer["problems"], ["gates failed in the worktree"])
        self._nothing_copied()

    def test_gates_that_fail_here(self):
        self.agent_works()
        self.run_gates.side_effect = [(0, PASSED), (1, PASSED)]
        code, answer, _ = self.call("--plan", PLAN)
        self.assertEqual(code, 1)
        self.assertIn("after the files were copied", answer["problems"][0])
        self.assertNotIn(TASK, self.read(self.root / PLAN))

    def test_a_gate_that_cannot_run(self):
        self.agent_works()
        self.run_gates.side_effect = common.CannotRunError("no python")
        code, _, err = self.call()
        self.assertEqual(code, 3)
        self.assertIn("no python", err)

    def test_a_commit_with_no_trailer(self):
        self.agent_works()
        code, _, err = self.call("--commit")
        self.assertEqual(code, 2)
        self.assertIn("--commit needs --trailer", err)
        self._nothing_copied()

    def test_a_report_that_cannot_be_read(self):
        code, _, err = self.call("--report", "/nonexistent/r.json")
        self.assertEqual(code, 3)
        self.assertIn("cannot read the report", err)

    def test_a_task_that_is_already_in_the_plan(self):
        self.agent_works()
        self.write(self.root, PLAN, PLAN_TEXT + f"| {TASK} | done |\n")
        with self.assertRaises(ValueError):
            self.call("--plan", PLAN)


class Merging(_Repo):
    """A file that changed here since the worktree was made."""

    def _main_changes(self, text: str) -> None:
        self.write(self.root, "src/old.txt", text)
        _git(self.root, "commit", "-q", "-am", "moved on")

    def test_a_change_elsewhere_in_the_file_is_merged(self):
        self.agent_works()
        self._main_changes("ONE\ntwo\nthree\nfour\nfive\n")
        code = self.call()[0]
        self.assertEqual(code, 0)
        self.assertEqual(self.read(self.root / "src/old.txt"),
                         "ONE\ntwo\nTHREE\nfour\nfive\n")

    def test_a_change_to_the_same_line_stops_everything(self):
        self.agent_works()
        self._main_changes("one\ntwo\nthree!\nfour\nfive\n")
        code, answer, _ = self.call()
        self.assertEqual(code, 1)
        self.assertEqual(answer["conflicts"], ["src/old.txt"])
        self.assertFalse((self.root / "src/new.py").exists())
        self.assertEqual(self.read(self.root / "src/old.txt"),
                         "one\ntwo\nthree!\nfour\nfive\n")

    def test_a_file_the_agent_deleted_and_main_changed(self):
        self.agent_works()
        (self.tree / "src/other.txt").unlink()
        self.write(self.tree, f".agent/reports/{TASK}.json", json.dumps(
            {**REPORT, "files_changed": [*REPORT["files_changed"],
                                         "src/other.txt"]}))
        self.write(self.root, "src/other.txt", "changed\n")
        _git(self.root, "commit", "-q", "-am", "moved on")
        self.assertEqual(self.call()[1]["conflicts"], ["src/other.txt"])


class Finding(_Repo):
    """Which worktree is meant."""

    def test_by_the_progress_file(self):
        self.agent_works()
        self.write(self.tree, f".agent/progress/{TASK}.md", "x")
        argv = [TASK, "--role", ROLE, "--flavour", "markdown",
                "--skip-tool-check"]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(takeback.main(argv, root=self.root), 0)

    def test_by_a_folder(self):
        found = takeback.worktree(self.root, TASK, "", str(self.tree))
        self.assertEqual(found, self.tree)

    def test_none_found(self):
        argv = ["R-7", "--role", ROLE, "--flavour", "m"]
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code = takeback.main(argv, root=self.root)
        self.assertEqual(code, 2)
        self.assertIn("cannot find one worktree", err.getvalue())

    def test_two_found(self):
        second = self.root / ".claude" / "worktrees" / "agent-x2"
        _git(self.root, "worktree", "add", "-q", "-b", "wt-x2", str(second))
        for tree in (self.tree, second):
            self.write(tree, f".agent/progress/{TASK}.md", "x")
        with self.assertRaises(common.UsageError):
            takeback.worktree(self.root, TASK, "", "")

    def test_a_role_that_does_not_exist(self):
        argv = [TASK, "--role", "cook", "--flavour", "m", "--agent", "x1"]
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(takeback.main(argv, root=self.root), 2)

    def test_the_role_and_flavour_are_needed(self):
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit),
        ):
            takeback.main([TASK, "--agent", "x1"], root=self.root)


class ToolMatching(unittest.TestCase):
    """How a required tool is found in the log."""

    def test_a_make_target_and_a_tool(self):
        entries = [
            {"ok": True, "command": "cd m && make py-release 2>&1"},
            {"ok": True, "command": "python3 -B -m tools.agent_tools.gate m"},
        ]
        self.assertTrue(takeback._ran("make py-release", entries))
        self.assertTrue(takeback._ran("gate", entries))
        self.assertFalse(takeback._ran("make py-test", entries))
        self.assertFalse(takeback._ran("golden_one", entries))

    def test_a_tool_whose_name_starts_like_another(self):
        entries = [{"ok": True, "command": "python3 -B -m tools.agent_tools."
                    "golden_one_x a"}]
        self.assertFalse(takeback._ran("golden_one", entries))

    def test_a_failed_run_does_not_count(self):
        entries = [{"ok": False, "command": "make py-release"}]
        self.assertFalse(takeback._ran("make py-release", entries))


class Salvaging(_Repo):
    """What an agent that did not finish leaves behind."""

    def _salvage(self, *more: str):
        argv = [TASK, "--salvage", "--agent", "x1", *more]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = takeback.main(argv, root=self.root)
        return code, json.loads(out.getvalue()) if out.getvalue() else None

    def _unfinished(self):
        self.write(self.tree, "src/new.py", "half\n")
        self.write(self.tree, f".agent/progress/{TASK}.md", "# Progress\n")
        self.write(self.tree, ".agent/progress/tools.log", '{"ok": true}\n')

    def test_the_files_and_the_progress_are_saved_and_committed(self):
        self._unfinished()
        code, answer = self._salvage("--commit", "--trailer", TRAILER)
        self.assertEqual(code, 0)
        self.assertEqual(answer["files"], ["src/new.py"])
        self.assertEqual(self.read(self.root / "src/new.py"), "half\n")
        for name in (f"{TASK}.md", f"{TASK}.log"):
            self.assertTrue((self.root / ".agent/progress" / name).is_file())
        message = _git(self.root, "log", "-1", "--format=%B")
        self.assertTrue(message.startswith(f"wip: {TASK}\n"))
        self.assertIn(TRAILER, message)

    def test_without_a_commit_nothing_is_committed(self):
        self._unfinished()
        code, answer = self._salvage()
        self.assertEqual((code, answer["committed"]), (0, False))
        self.assertIn("start", _git(self.root, "log", "-1", "--format=%s"))

    def test_a_worktree_with_no_changes(self):
        code, answer = self._salvage("--commit", "--trailer", TRAILER)
        self.assertEqual((code, answer["files"], answer["committed"]),
                         (0, [], False))

    def test_a_conflict_stops_it(self):
        self.write(self.tree, "src/old.txt", "agent\n")
        self.write(self.root, "src/old.txt", "main\n")
        _git(self.root, "commit", "-q", "-am", "moved on")
        code, answer = self._salvage()
        self.assertEqual((code, answer["conflicts"]), (1, ["src/old.txt"]))
        self.assertEqual(self.read(self.root / "src/old.txt"), "main\n")


class AsAScript(unittest.TestCase):
    """The module runs as a script."""

    def test_run_as_a_script(self):
        with (
            mock.patch("sys.argv", ["takeback", "R-1", "--salvage"]),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(takeback.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 2)
