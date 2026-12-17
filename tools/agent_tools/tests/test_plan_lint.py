# python-kind: test
"""Tests of plan_lint and the plan reader."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import plan_lint

REPOSITORY = Path(__file__).resolve().parents[3]
PYTHON = "python/docs/design/python-checker-delivery-plan.md"
COMPOSE = "docker-compose/docs/design/compose-checker-delivery-plan.md"
DOCKERFILE = "docker/docs/design/dockerfile-checker-delivery-plan.md"
HEAD = "| ID | Task | Depends on | Done when |\n|---|---|---|---|\n"
NAME = "plan.md"


def _run(root: Path, name: str) -> tuple[int, dict[str, object], str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = plan_lint.main([name], root=root)
    text = out.getvalue()
    return code, json.loads(text) if text else {}, err.getvalue()


class _Case(unittest.TestCase):
    def lint(self, text: str) -> tuple[int, dict[str, object]]:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        (root / NAME).write_text(text, encoding="utf-8")
        code, answer, _ = _run(root, NAME)
        return code, answer

    def _problem(self, rows: str, expected: str) -> None:
        code, answer = self.lint(HEAD + rows)
        self.assertEqual(code, 1)
        self.assertIn(expected, "\n".join(answer["problems"]))


class Faults(_Case):
    """Each thing that stops a plan from being run."""

    def test_an_id_used_twice(self):
        self._problem(
            "| A-1 | one | none | runs |\n| A-1 | two | none | runs |\n",
            "line 4: A-1 is already on line 3",
        )

    def test_a_dependency_that_is_not_a_task(self):
        self._problem("| A-1 | one | A-9 | runs |\n", 'depends on "A-9"')

    def test_a_dependency_on_a_phase(self):
        self._problem("| A-1 | one | all | runs |\n", 'depends on "all"')

    def test_a_range_with_a_hole(self):
        self._problem(
            "| A-1 | one | none | runs |\n| A-3 | two | A-1 to A-2 | runs |\n",
            'depends on "A-1 to A-2"',
        )

    def test_a_range_over_two_prefixes(self):
        self._problem(
            "| A-1 | one | none | runs |\n| B-2 | two | A-1 to B-2 | runs |\n",
            'depends on "A-1 to B-2"',
        )

    def test_a_range_that_runs_backwards(self):
        self._problem("| A-1 | one | A-3 to A-2 | runs |\n", "A-3 to A-2")

    def test_a_range_of_words(self):
        self._problem("| A-1 | one | here to there | runs |\n", "here to")

    def test_no_done_when(self):
        self._problem("| A-1 | one | none |  |\n", 'A-1 has no "Done when"')

    def test_a_cycle(self):
        self._problem(
            "| A-1 | one | A-2 | runs |\n| A-2 | two | A-1 | runs |\n"
            "| A-3 | three | none | runs |\n",
            "in a dependency cycle, or waiting on one: A-1, A-2",
        )

    def test_a_row_of_the_wrong_width(self):
        self._problem(
            "| A-1 | `text|json` | none | runs |\n",
            "line 3: the row has 5 cells, not 4",
        )

    def test_no_task_table(self):
        code, answer = self.lint("# A plan\n\n| Item | Owner |\n|---|---|\n")
        self.assertEqual(code, 1)
        self.assertIn("no task table", answer["problems"][0])

    def test_a_line_of_bars_that_is_not_a_table(self):
        code, _ = self.lint("| not a table |\n\ntext\n\n| a |\n| b |\n")
        self.assertEqual(code, 1)


class Order(_Case):
    """The order a sound plan is printed in."""

    def test_dependencies_first_and_numbers_as_numbers(self):
        code, answer = self.lint(
            HEAD + "| R10-1 | ten | none | runs |\n"
            "| R4-1 | four | none | runs |\n"
            "| R4-2 | both | R4-1, R10-1, Jon | runs |\n"
        )
        self.assertEqual(code, 0)
        self.assertEqual(answer["order"], ["R4-1", "R10-1", "R4-2"])

    def test_a_range(self):
        code, answer = self.lint(
            HEAD + "| A-3 | three | A-1 to A-2 | runs |\n"
            "| A-2 | two | none | runs |\n| A-1 | one | none | runs |\n"
        )
        self.assertEqual(code, 0)
        self.assertEqual(answer["order"], ["A-1", "A-2", "A-3"])

    def test_a_row_with_no_closing_bar(self):
        code, _ = self.lint(HEAD + "| A-1 | one | none | runs\n")
        self.assertEqual(code, 0)

    def test_an_escaped_bar(self):
        code, _ = self.lint(HEAD + "| A-1 | `a\\|b` | none | runs |\n")
        self.assertEqual(code, 0)


class RealPlans(unittest.TestCase):
    """What the tool says of the plans the flavours were built from."""

    def test_python_can_be_run(self):
        code, answer, _ = _run(REPOSITORY, PYTHON)
        self.assertEqual((code, answer["problems"]), (0, []))
        order = answer["order"]
        self.assertLess(order.index("T0-1"), order.index("S-1"))

    def test_dockerfile_can_be_run(self):
        code, answer, _ = _run(REPOSITORY, DOCKERFILE)
        self.assertEqual((code, answer["problems"]), (0, []))

    def test_compose_has_the_faults_it_has(self):
        code, answer, _ = _run(REPOSITORY, COMPOSE)
        text = "\n".join(answer["problems"])
        self.assertEqual(code, 1)
        self.assertIn("line 116: the row has 5 cells", text)
        self.assertIn('B-5 depends on "all"', text)
        self.assertIn("in a dependency cycle", text)


class Refusals(unittest.TestCase):
    """What is not a problem in a plan, but no answer at all."""

    def test_outside_the_repository(self):
        code, _, err = _run(REPOSITORY, "../plan.md")
        self.assertEqual(code, 2)
        self.assertIn("outside", err)

    def test_a_plan_that_is_not_there(self):
        code, _, err = _run(REPOSITORY, "no-such-plan.md")
        self.assertEqual(code, 3)
        self.assertIn("cannot read", err)

    def test_run_as_a_script(self):
        with (
            mock.patch.object(sys, "argv", ["plan_lint", PYTHON]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(plan_lint.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
