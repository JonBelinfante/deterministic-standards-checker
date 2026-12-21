# python-kind: test
"""Tests of plan_ops, and of the plan functions it uses."""

from __future__ import annotations

import contextlib
import io
import itertools
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, plan, plan_lint, plan_ops, takeback

REPOSITORY = Path(__file__).resolve().parents[3]
REAL = "markdown/docs/design/markdown-checker-delivery-plan.md"
NAME = "x/docs/plan.md"
ENCODING = "utf-8"
TABLE = """# Plan

| ID | Task | Depends on | Done when |
|---|---|---|---|
| A-1 | Write `x/Makefile` and `x/a.py` with new targets here | none | Done. |
| A-2 | Write `x/Makefile` and `x/b.py` with more targets here | none | Done. |
| A-3 | Write `x/docs/` with the guide pages of it all | none | Done. |
| A-4 | Write `x/docs/guide.md` once all the other pages exist | A-1 | Done. |
| A-5 | `make py-release` | A-1 | Done. |
| A-6 | Release it, when Jon says so, with enough words | A-1, Jon | Done. |

## Status

| ID | Done |
|---|---|
"""
PASSED = [{"gate": "test", "ran": True, "passed": True}]


class TheFunctions(unittest.TestCase):
    """Paths, overlaps, groups and warnings."""

    def setUp(self):
        self.plan = plan.read(TABLE)
        self.task = {one.name: one for one in self.plan.tasks}

    def test_the_paths_a_task_names(self):
        self.assertEqual(
            plan.paths_of(self.task["A-1"]), {"x/Makefile", "x/a.py"}
        )

    def test_a_makefile_target_names_the_makefile(self):
        text = TABLE.replace(
            "| A-5 | `make py-release` |",
            "| A-5 | Add the target `make py-x` and `x/c.py` here |",
        )
        named = {one.name: one for one in plan.read(text).tasks}
        task = named["A-5"]
        self.assertEqual(plan.paths_of(task), {"x/c.py", "x/Makefile"})
        self.assertEqual(
            plan.overlaps(task, self.task["A-1"]), ["x/Makefile"]
        )

    def test_two_tasks_that_name_the_same_file(self):
        self.assertEqual(
            plan.overlaps(self.task["A-1"], self.task["A-2"]), ["x/Makefile"]
        )

    def test_a_folder_holds_the_files_in_it(self):
        self.assertEqual(
            plan.overlaps(self.task["A-3"], self.task["A-4"]), ["x/docs/"]
        )
        self.assertEqual(
            plan.overlaps(self.task["A-4"], self.task["A-3"]),
            ["x/docs/guide.md"],
        )

    def test_tasks_with_nothing_in_common(self):
        self.assertEqual(
            plan.overlaps(self.task["A-1"], self.task["A-3"]), []
        )

    def test_the_groups_keep_overlapping_tasks_apart(self):
        tasks = [self.task[name] for name in ("A-1", "A-2", "A-3")]
        self.assertEqual(plan.batches(tasks), [["A-1", "A-3"], ["A-2"]])

    def test_ready_and_jon(self):
        names = [one.name for one in plan.ready(self.plan)]
        self.assertEqual(names, ["A-1", "A-2", "A-3"])
        done = plan.read(plan.add_status(TABLE, "A-1", "x"))
        self.assertEqual([one.name for one in plan.ready(done)],
                         ["A-2", "A-3", "A-4", "A-5"])
        with_jon = [one.name for one in plan.ready(done, jon=True)]
        self.assertIn("A-6", with_jon)

    def test_warnings(self):
        self.assertEqual(plan.warnings(self.plan), [
            "A-5: only a command: merge it into a task next to it, or run "
            "it without an agent",
        ])

    def test_a_task_under_eight_words(self):
        text = TABLE.replace(
            "Write `x/docs/` with the guide pages of it all",
            "Write `x/docs/` now",
        )
        self.assertEqual(
            plan.warnings(plan.read(text)),
            ["A-3: under 8 words: merge it into a task next to it",
             plan.warnings(self.plan)[0]],
        )


def _assert_apart(case: unittest.TestCase, tasks, groups) -> None:
    """Check that no group holds two tasks that name the same path.

    Args:
        case: The test.
        tasks: The tasks that were grouped.
        groups: The groups of task IDs.
    """
    for group in groups:
        members = [one for one in tasks if one.name in group]
        for first, second in itertools.combinations(members, 2):
            case.assertEqual(plan.overlaps(first, second), [])


class TheRealPlan(unittest.TestCase):
    """The Markdown plan, run from the start with nothing done."""

    def _text(self):
        text = (REPOSITORY / REAL).read_text(encoding=ENCODING)
        return text.partition("| ID | Done |\n| --- | --- |\n")[0] + (
            "| ID | Done |\n| --- | --- |\n"
        )

    def test_the_whole_plan_is_ordered_and_no_group_overlaps(self):
        text = self._text()
        done: list[str] = []
        found = plan.read(text)
        while True:
            rows = "".join(f"| {name} | x |\n" for name in done)
            tasks = plan.ready(plan.read(text + rows), jon=True)
            if not tasks:
                break
            _assert_apart(self, tasks, plan.batches(tasks))
            done += [one.name for one in tasks]
        self.assertEqual(sorted(done), sorted(one.name for one in found.tasks))
        self.assertEqual(done[0], "T0-1")

    def test_the_makefile_pairs_are_kept_apart(self):
        found = plan.read(self._text())
        makefile = [
            one for one in found.tasks
            if "markdown/Makefile" in plan.paths_of(one)
        ]
        self.assertGreaterEqual(len(makefile), 2)
        _assert_apart(self, makefile, plan.batches(makefile))
        self.assertGreater(len(plan.batches(makefile)), 1)


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.path = self.root / NAME
        self.path.parent.mkdir(parents=True)
        self.path.write_text(TABLE, encoding=ENCODING)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = plan_ops.main(list(argv), root=self.root)
        answer = json.loads(out.getvalue()) if out.getvalue() else None
        return code, answer, err.getvalue()


class Ready(_Case):
    """The ready command."""

    def test_the_tasks_their_overlaps_and_the_groups(self):
        code, answer, _ = self.run_main("ready", NAME)
        self.assertEqual(code, 0)
        first = answer["ready"][0]
        self.assertEqual(first["task"], "A-1")
        self.assertEqual(first["overlaps"], {"A-2": ["x/Makefile"]})
        self.assertEqual(answer["groups"], [["A-1", "A-3"], ["A-2"]])

    def test_a_task_that_waits_for_jon(self):
        self.path.write_text(plan.add_status(TABLE, "A-1", "x"),
                             encoding=ENCODING)
        without = self.run_main("ready", NAME)[1]["ready"]
        self.assertNotIn("A-6", [one["task"] for one in without])
        with_jon = self.run_main("ready", NAME, "--jon")[1]
        self.assertIn("A-6", [one["task"] for one in with_jon["ready"]])
        self.assertTrue(with_jon["ready"][-1]["waits_for_jon"])

    def test_a_plan_with_problems(self):
        self.path.write_text("# nothing\n", encoding=ENCODING)
        code, _, err = self.run_main("ready", NAME)
        self.assertEqual(code, 2)
        self.assertIn("does not pass plan_lint", err)

    def test_a_plan_that_is_not_there(self):
        self.assertEqual(self.run_main("ready", "x/none.md")[0], 3)

    def test_a_path_outside_the_repository(self):
        self.assertEqual(self.run_main("ready", "../plan.md")[0], 2)


class Status(_Case):
    """The status command."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(
            takeback, "run_gates", return_value=(0, PASSED)
        )
        self.gates = patcher.start()
        self.addCleanup(patcher.stop)

    def test_the_row_is_added_when_the_gates_pass(self):
        code, answer, _ = self.run_main(
            "status", NAME, "A-1", "--flavour", "markdown", "--date", "today"
        )
        self.assertEqual((code, answer["added"]), (0, True))
        self.assertTrue(
            self.path.read_text(encoding=ENCODING).endswith(
                "| A-1 | today |\n"
            )
        )
        self.gates.assert_called_once_with("markdown", ["test"], None)

    def test_the_date_is_today_by_default(self):
        self.run_main("status", NAME, "A-1", "--flavour", "markdown")
        self.assertRegex(self.path.read_text(encoding=ENCODING),
                         r"\| A-1 \| \d+ \w+ \d{4} \|\n$")

    def test_gates_that_fail_add_nothing(self):
        self.gates.return_value = (1, [{"gate": "test", "passed": False}])
        code, answer, _ = self.run_main(
            "status", NAME, "A-1", "--flavour", "markdown", "--gate", "build"
        )
        self.assertEqual((code, answer["added"]), (1, False))
        self.assertEqual(self.path.read_text(encoding=ENCODING), TABLE)
        self.assertEqual(self.gates.call_args.args[1], ["build"])

    def test_the_refusals(self):
        cases = (
            ("Z-9", "not in the plan"),
            ("A-4", "depends on tasks not done"),
        )
        for task, expected in cases:
            with self.subTest(task=task):
                code, _, err = self.run_main(
                    "status", NAME, task, "--flavour", "markdown"
                )
                self.assertEqual(code, 2)
                self.assertIn(expected, err)

    def test_a_task_that_is_already_done(self):
        self.path.write_text(plan.add_status(TABLE, "A-1", "x"),
                             encoding=ENCODING)
        err = self.run_main("status", NAME, "A-1", "--flavour", "markdown")[2]
        self.assertIn("already done", err)

    def test_a_gate_that_cannot_run(self):
        self.gates.side_effect = common.CannotRunError("no python")
        code, _, err = self.run_main(
            "status", NAME, "A-1", "--flavour", "markdown"
        )
        self.assertEqual(code, 3)
        self.assertIn("no python", err)


class AsAScript(unittest.TestCase):
    """The warnings of plan_lint, and the module as a script."""

    def test_plan_lint_prints_warnings_and_still_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / NAME).parent.mkdir(parents=True)
            (root / NAME).write_text(TABLE, encoding=ENCODING)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = plan_lint.main([NAME], root=root)
        answer = json.loads(out.getvalue())
        self.assertEqual((code, answer["passed"]), (0, True))
        self.assertEqual(len(answer["warnings"]), 1)

    def test_run_as_a_script(self):
        with (
            mock.patch("sys.argv", ["plan_ops", "ready", "../x.md"]),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(plan_ops.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 2)
