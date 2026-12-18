# python-kind: test
"""Tests of progress, and of the hook that logs an agent's tools."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, progress, roles

REPOSITORY = Path(__file__).resolve().parents[3]
HOOK = REPOSITORY / ".claude" / "hooks" / "log_tools.py"
ENCODING = "utf-8"
ROLE = "rule-implementer"
TASK = "R-1"
HOOK_GLOBALS = runpy.run_path(str(HOOK))


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.steps = roles.get(ROLE).progress_steps


class Writing(_Case):
    """Writing and reading the file."""

    def test_init_lists_the_steps_of_the_role_all_open(self):
        state = progress.init(self.root, TASK, ROLE)
        self.assertEqual([text for text, _ in state.steps], list(self.steps))
        self.assertEqual(state.next_step(), self.steps[0])
        self.assertTrue(progress.path_of(self.root, TASK).is_file())

    def test_init_never_overwrites(self):
        progress.init(self.root, TASK, ROLE)
        progress.done(self.root, TASK, "2", ["a.py"], "test passed")
        again = progress.init(self.root, TASK, ROLE)
        self.assertEqual(again.next_step(), self.steps[2])
        self.assertEqual(again.files, ("a.py",))

    def test_done_marks_every_step_before_it(self):
        progress.init(self.root, TASK, ROLE)
        state = progress.done(self.root, TASK, self.steps[2])
        self.assertEqual([flag for _, flag in state.steps][:4],
                         [True, True, True, False])

    def test_files_and_the_gate_are_kept_once(self):
        progress.init(self.root, TASK, ROLE)
        progress.done(self.root, TASK, "1", ["a.py", "b.py"], "test: passed")
        state = progress.done(self.root, TASK, "2", ["a.py", "c.py"])
        self.assertEqual(state.files, ("a.py", "b.py", "c.py"))
        self.assertEqual(state.gate, "test: passed")

    def test_the_file_reads_back_the_same(self):
        progress.init(self.root, TASK, ROLE)
        written = progress.done(self.root, TASK, "3", ["a.py"], "x")
        self.assertEqual(progress.load(self.root, TASK), written)

    def test_every_step_done(self):
        progress.init(self.root, TASK, ROLE)
        state = progress.done(self.root, TASK, str(len(self.steps)))
        self.assertEqual(state.next_step(), "")
        self.assertIn("Every step is done.", progress.describe(state))

    def test_every_role_can_start(self):
        for name in roles.load():
            with self.subTest(role=name):
                state = progress.init(self.root, f"T-{name}", name)
                self.assertEqual(state.role, name)


class Refusing(_Case):
    """What is refused."""

    def test_an_unknown_role(self):
        with self.assertRaises(common.UsageError):
            progress.init(self.root, TASK, "cook")

    def test_a_file_for_another_role(self):
        progress.init(self.root, TASK, ROLE)
        with self.assertRaises(common.UsageError):
            progress.init(self.root, TASK, "architect")

    def test_an_unknown_step(self):
        progress.init(self.root, TASK, ROLE)
        for step in ("99", "dance"):
            with self.subTest(step=step), self.assertRaises(
                common.UsageError
            ):
                progress.done(self.root, TASK, step)

    def test_no_file(self):
        with self.assertRaises(common.UsageError):
            progress.load(self.root, TASK)

    def test_a_task_name_that_is_a_path(self):
        with self.assertRaises(common.UsageError):
            progress.path_of(self.root, "../x")

    def test_a_file_with_no_steps(self):
        path = progress.path_of(self.root, TASK)
        path.parent.mkdir(parents=True)
        path.write_text("# nothing\n", encoding=ENCODING)
        with self.assertRaises(common.UsageError):
            progress.load(self.root, TASK)


class TheCommand(_Case):
    """The command line."""

    def _main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = progress.main(list(argv), root=self.root)
        return code, out.getvalue(), err.getvalue()

    def test_init_done_show(self):
        code, out, _ = self._main("init", TASK, ROLE)
        self.assertEqual(code, 0)
        self.assertIn(f"Next step: {self.steps[0]}", out)
        out = self._main("done", TASK, "1", "--file", "a.py",
                         "--gate", "ok")[1]
        self.assertIn(f"Next step: {self.steps[1]}", out)
        out = self._main("show", TASK)[1]
        self.assertIn("- `a.py`", out)

    def test_a_refusal(self):
        code, out, err = self._main("show", TASK)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("no progress file", err)

    def test_from_a_folder_below_the_root(self):
        (self.root / ".git").write_text("gitdir: x", encoding=ENCODING)
        below = self.root / "markdown" / "docs"
        below.mkdir(parents=True)
        self.assertEqual(progress.checkout_of(below), self.root)
        self.assertEqual(progress.checkout_of(self.root), self.root)

    def test_a_folder_in_no_checkout(self):
        self.assertEqual(progress.checkout_of(self.root), self.root)

    def test_run_as_a_script(self):
        with (
            mock.patch("sys.argv", ["progress", "show", "T"]),
            mock.patch("pathlib.Path.cwd", return_value=self.root),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(progress.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 2)


class TheLogHook(_Case):
    """The hook that logs the tools an agent ran."""

    def _call(self, command, event="PostToolUse", cwd=None, tool="Bash"):
        return {"tool_name": tool, "hook_event_name": event,
                "tool_input": {"command": command},
                "cwd": str(cwd or self.root)}

    def _log(self, tree):
        path = tree / ".agent" / "progress" / "tools.log"
        lines = path.read_text(encoding=ENCODING).splitlines()
        return [json.loads(line) for line in lines]

    def _send(self, call):
        with (
            mock.patch("sys.stdin", io.StringIO(json.dumps(call))),
        ):
            return HOOK_GLOBALS["main"]()

    def test_a_tool_run_is_logged_as_ok(self):
        command = "python3 -B -m tools.agent_tools.gate x test"
        self.assertEqual(self._send(self._call(command)), 0)
        self.assertEqual(self._log(self.root), [
            {"ok": True, "command": command}
        ])

    def test_a_failure_is_logged_as_failed(self):
        self._send(self._call("make py-test", "PostToolUseFailure"))
        self.assertEqual(self._log(self.root)[0]["ok"], False)

    def test_the_worktree_of_the_call_gets_the_log(self):
        tree = self.root / ".claude" / "worktrees" / "agent-1"
        (tree / "markdown").mkdir(parents=True)
        self._send(self._call("make py-release", cwd=tree / "markdown"))
        self.assertEqual(len(self._log(tree)), 1)
        self.assertFalse((self.root / ".agent").exists())

    def test_what_is_not_worth_logging(self):
        self._send(self._call("ls -la"))
        self._send(self._call("make py-test", tool="Read"))
        self._send({"tool_name": "Bash", "tool_input": "x"})
        self.assertFalse((self.root / ".agent").exists())

    def test_it_never_blocks(self):
        for text in ("not json", "[]"):
            with (
                self.subTest(text=text),
                mock.patch("sys.stdin", io.StringIO(text)),
            ):
                self.assertEqual(HOOK_GLOBALS["main"](), 0)

    def test_a_log_that_cannot_be_written_does_not_block(self):
        (self.root / ".agent").write_text("a file", encoding=ENCODING)
        self.assertEqual(self._send(self._call("make x")), 0)

    def test_run_as_a_script(self):
        done = subprocess.run(
            [sys.executable, "-B", str(HOOK)],
            input=json.dumps(self._call("make py-test")),
            capture_output=True, text=True, check=False, timeout=30,
        )
        self.assertEqual(done.returncode, 0)
        self.assertEqual(len(self._log(self.root)), 1)
