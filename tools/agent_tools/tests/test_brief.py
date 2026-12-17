# python-kind: test
"""Tests of brief."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import brief

REPOSITORY = Path(__file__).resolve().parents[3]
PYTHON = "python/docs/design/python-checker-delivery-plan.md"
NAME = "python/docs/design/plan.md"
AGENT = "rule-implementer"
PLAN = """# A plan

## 1. Rules for every task

- Change nothing under `bash/`.

## 2. Tasks

| ID | Task | Depends on | Done when |
|---|---|---|---|
| A-1 | Write `python/docs/a.md` | none | It is written. |
| A-2 | Build on it | A-1 | The tests pass. |
| A-3 | Release it | A-1, Jon | Jon has asked. |

## 3. Status

| ID | Done |
|---|---|
"""
DONE = "| A-1 | 17 December 2026 |\n"
NOT_DONE = "| A-1 | no |\n"


def _run(root: Path, *argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = brief.main(list(argv), root=root)
    return code, out.getvalue(), err.getvalue()


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.write(PLAN + DONE)

    def write(self, text: str, name: str = NAME) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def ask(self, task: str, *more: str, name: str = NAME) -> tuple[
        int, str, str
    ]:
        return _run(self.root, name, task, "--agent", AGENT, *more)

    def _refused(self, task: str, expected: str, *more: str) -> None:
        code, out, err = self.ask(task, *more)
        self.assertEqual((code, out), (2, ""))
        self.assertIn(expected, err)


class Writing(_Case):
    """What a brief holds."""

    def test_the_seven_headings_in_order(self):
        code, out, _ = self.ask("A-1")
        self.assertEqual(code, 0)
        heads = [line for line in out.splitlines() if line.startswith("## ")]
        self.assertEqual(heads, [
            "## Role", "## Read first", "## Do", "## Never", "## Done when",
            "## Stop and raise", "## Report",
        ])

    def test_the_standing_rules_word_for_word(self):
        out = self.ask("A-1")[1]
        self.assertIn(
            "## Never\n\n- Change nothing under `bash/`.\n\n## Done", out
        )

    def test_the_paths_the_row_names(self):
        out = self.ask("A-1")[1]
        self.assertIn(
            f"- `CLAUDE.md`\n- `{NAME}`\n- `python/docs/a.md`\n", out
        )

    def test_the_schema_of_the_agent(self):
        out = self.ask("A-1")[1]
        self.assertIn(f"tools/agent_tools/schemas/{AGENT}.json", out)

    def test_a_task_whose_dependency_is_done(self):
        self.assertEqual(self.ask("A-2")[0], 0)

    def test_a_task_that_waited_for_jon(self):
        self.assertEqual(self.ask("A-3", "--jon")[0], 0)

    def test_gates(self):
        out = self.ask("A-2", "--gate", "test", "--gate", "branch")[1]
        self.assertIn("tools.agent_tools.gate python test branch`.", out)

    def test_to_a_file(self):
        code, out, _ = self.ask("A-1", "--out", ".agent/briefs/a-1.md")
        self.assertEqual((code, out), (0, ""))
        written = self.root / ".agent/briefs/a-1.md"
        self.assertIn("## Role", written.read_text("utf-8"))


class Refusing(_Case):
    """The briefs that are not written."""

    def test_no_such_task(self):
        self._refused("Z-9", "the task is not in the plan: Z-9")

    def test_a_task_in_the_plan_twice(self):
        self.write(PLAN.replace("| A-2 |", "| A-1 |"))
        self._refused("A-1", "A-1 is already on")

    def test_a_dependency_that_cannot_be_read(self):
        self.write(PLAN.replace("| Build on it | A-1 |", "| Build | all |"))
        self._refused("A-2", 'depends on "all"')

    def test_a_task_with_no_done_when(self):
        self.write(PLAN.replace("| It is written. |", "|  |"))
        self._refused("A-1", 'A-1 has no "Done when"')

    def test_a_dependency_with_no_status_row(self):
        self.write(PLAN)
        self._refused("A-2", "not marked done: A-1")

    def test_a_dependency_marked_no(self):
        self.write(PLAN + NOT_DONE)
        self._refused("A-2", "not marked done: A-1")

    def test_a_task_that_waits_for_jon(self):
        self._refused("A-3", "waits for Jon")

    def test_a_plan_with_no_standing_rules(self):
        self.write(PLAN.replace("Rules for every task", "Notes"))
        self._refused("A-1", "no section")

    def test_an_agent_with_no_schema(self):
        code, _, err = _run(self.root, NAME, "A-1", "--agent", "nobody")
        self.assertEqual(code, 2)
        self.assertIn("no report schema", err)

    def test_a_gate_for_a_folder_that_is_no_flavour(self):
        self.write(PLAN, "other/plan.md")
        code, _, err = self.ask("A-1", "--gate", "test", name="other/plan.md")
        self.assertEqual(code, 2)
        self.assertIn("no flavour", err)

    def test_a_file_outside_the_repository(self):
        self._refused("A-1", "outside", "--out", "../brief.md")

    def test_a_plan_that_is_not_there(self):
        code, _, err = self.ask("A-1", name="python/none.md")
        self.assertEqual(code, 3)
        self.assertIn("cannot read", err)


class RealPlan(unittest.TestCase):
    """The plan the Python checker was built from."""

    def test_the_same_bytes_every_time(self):
        first = _run(REPOSITORY, PYTHON, "T0-1", "--agent", AGENT)
        self.assertEqual(first[0], 0)
        self.assertIn("Package skeleton", first[1])
        self.assertIn("One task, one agent run", first[1])
        self.assertNotIn("How an agent takes a task", first[1])
        self.assertEqual(
            _run(REPOSITORY, PYTHON, "T0-1", "--agent", AGENT), first
        )

    def test_run_as_a_script(self):
        argv = ["brief", PYTHON, "T0-1", "--agent", AGENT]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(brief.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
