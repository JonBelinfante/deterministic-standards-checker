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

from tools.agent_tools import brief, common, progress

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

    def test_the_headings_in_order(self):
        code, out, _ = self.ask("A-1")
        self.assertEqual(code, 0)
        heads = [line for line in out.splitlines() if line.startswith("## ")]
        self.assertEqual(heads, [
            "## Role", "## From the orchestrator", "## Read first",
            "## Do", "## Never", "## Done when", "## Report",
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

    def test_the_shared_rules_are_named_and_not_copied(self):
        out = self.ask("A-1")[1]
        self.assertIn("Read `docs/agents/shared-rules.md` first", out)
        self.assertNotIn("Stop, and put it in", out)
        self.assertNotIn("## Stop and raise", out)

    def test_a_worktree_role_is_told_to_write_the_report_with_the_tool(self):
        out = self.ask("A-1")[1]
        self.assertIn(
            "tools.agent_tools.report_check rule-implementer --write A-1", out
        )

    def test_another_role_is_not(self):
        out = _run(self.root, NAME, "A-1", "--agent", "architect")[1]
        self.assertNotIn("--write", out)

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


class Facts(_Case):
    """What is filled in, and the line that starts the agent."""

    def test_to_a_file_and_the_line_that_starts_the_agent(self):
        code, out, _ = self.ask("A-1", "--out", ".agent/briefs/a-1.md")
        written = self.root / ".agent/briefs/a-1.md"
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            f"Task: A-1. Flavour: python. Brief: {written}. "
            "Read it first.\n",
        )
        self.assertIn("## Role", written.read_text("utf-8"))

    def test_the_flavour_is_filled_in_from_flavours_json(self):
        out = self.ask("A-1")[1]
        self.assertIn(
            "- Task: A-1.\n- Flavour: python. Folder: `python/`. Package: "
            "`pythoncheck`. Rule prefix: `PYT-`. Interpreter: "
            "`python3.12`. Samples end in `.py`.\n", out,
        )

    def test_the_lines_of_the_orchestrator(self):
        out = self.ask("A-1", "--extra", "Module: rules_x", "--extra", "Y")[1]
        self.assertIn("`.py`.\n- Module: rules_x\n- Y\n\n## Read", out)

    def test_the_gates_of_the_role_are_the_default(self):
        out = self.ask("A-1")[1]
        self.assertIn("gate python test architecture complexity docs`.", out)

    def test_a_gate_given_replaces_the_default(self):
        out = self.ask("A-1", "--gate", "build")[1]
        self.assertIn("gate python build`.", out)
        self.assertNotIn("architecture", out)

    def test_a_role_with_no_gates_has_no_check(self):
        code, out, _ = _run(self.root, NAME, "A-1", "--agent", "architect")
        self.assertEqual(code, 0)
        self.assertNotIn("Check it with", out)

    def test_a_plan_in_no_flavours_folder(self):
        self.write(PLAN, "other/plan.md")
        code, out, _ = _run(
            self.root, "other/plan.md", "A-1", "--agent", "architect"
        )
        self.assertEqual(code, 0)
        self.assertIn("- Task: A-1.\n\n## Read", out)

    def test_every_flavour_in_flavours_json_gets_its_own_facts(self):
        for name, flavour in common.load_flavours().items():
            plan = f"{flavour.folder}/docs/design/plan.md"
            self.write(PLAN + DONE, plan)
            out = _run(self.root, plan, "A-1", "--agent", "architect")[1]
            with self.subTest(flavour=name):
                self.assertIn(f"Flavour: {name}.", out)
                self.assertIn(f"`{flavour.rule_prefix}`", out)


class Resuming(_Case):
    """A brief for an agent that carries on from a salvaged one."""

    def _stopped(self):
        progress.init(self.root, "A-1", AGENT)
        progress.done(self.root, "A-1", "2", ["python/a.py"], "test: failed")

    def test_the_progress_so_far(self):
        self._stopped()
        code, out, _ = self.ask("A-1", "--resume")
        self.assertEqual(code, 0)
        heads = [line for line in out.splitlines() if line.startswith("## ")]
        self.assertEqual(heads[:3], [
            "## Role", "## From the orchestrator", "## Progress so far",
        ])
        self.assertIn("committed on this branch as `wip: A-1`", out)
        self.assertIn("Files it wrote:\n\n- `python/a.py`", out)
        self.assertIn("Last gate: test: failed", out)
        self.assertIn(
            "first step not done: "
            f"{progress.load(self.root, 'A-1').next_step()}.", out,
        )

    def test_without_the_flag_there_is_no_such_section(self):
        self._stopped()
        self.assertNotIn("Progress so far", self.ask("A-1")[1])

    def test_a_file_with_nothing_done_and_no_files(self):
        progress.init(self.root, "A-1", AGENT)
        out = self.ask("A-1", "--resume")[1]
        self.assertIn("Steps done: none.", out)
        self.assertIn("Files it wrote:\n\n- none", out)

    def test_every_step_done(self):
        progress.init(self.root, "A-1", AGENT)
        steps = len(progress.load(self.root, "A-1").steps)
        progress.done(self.root, "A-1", str(steps))
        self.assertIn("none, so report", self.ask("A-1", "--resume")[1])

    def test_no_progress_file(self):
        self._refused("A-1", "no progress file for A-1", "--resume")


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
