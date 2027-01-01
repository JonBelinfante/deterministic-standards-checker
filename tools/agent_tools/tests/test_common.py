# python-kind: test
"""Tests of the shared helpers."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest
from unittest import mock

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[3]
SECONDS = 60


class TheChildProcess(unittest.TestCase):
    def test_the_code_and_both_outputs_are_kept(self):
        script = "import sys; print('out'); sys.exit('err')"
        done = common.run([sys.executable, "-c", script], ROOT, SECONDS)
        self.assertEqual(done, common.Done(1, "out\nerr\n"))

    def test_a_missing_command_cannot_run(self):
        with self.assertRaisesRegex(common.CannotRunError, "not found"):
            common.run(["no-such-command-here"], ROOT, SECONDS)

    def test_a_slow_command_cannot_run(self):
        script = "import time; time.sleep(30)"
        with self.assertRaisesRegex(common.CannotRunError, "timed out"):
            common.run([sys.executable, "-c", script], ROOT, 0)


class TheHeartbeat(unittest.TestCase):
    def test_a_long_command_writes_progress_lines(self):
        script = "import time; time.sleep(1.5)"
        with (
            mock.patch.object(common, "BEAT_SECONDS", 0.5),
            mock.patch.object(common.events, "log") as log,
        ):
            done = common.run([sys.executable, "-c", script], ROOT, SECONDS)
        self.assertEqual(done.code, 0)
        self.assertGreaterEqual(log.call_count, 2)
        self.assertEqual(log.call_args.args[1:3], ("run", "progress"))
        self.assertGreater(log.call_args.kwargs["waited"], 0)

    def test_a_quick_command_writes_none(self):
        with mock.patch.object(common.events, "log") as log:
            common.run([sys.executable, "-c", "pass"], ROOT, SECONDS)
        log.assert_not_called()


class TheJson(unittest.TestCase):
    def test_keys_are_sorted_with_an_indent_and_a_final_newline(self):
        self.assertEqual(
            common.render({"b": 1, "a": 2}), '{\n  "a": 2,\n  "b": 1\n}\n'
        )


class ThePaths(unittest.TestCase):
    def test_a_path_inside_is_resolved(self):
        self.assertEqual(
            common.inside(ROOT, "tools/../tools"), ROOT / "tools"
        )

    def test_the_folder_itself_is_inside(self):
        self.assertEqual(common.inside(ROOT, "."), ROOT)

    def test_a_path_outside_is_refused(self):
        with self.assertRaisesRegex(common.UsageError, "outside"):
            common.inside(ROOT, "../elsewhere")


class TheTables(unittest.TestCase):
    def test_each_table_is_read_as_rows(self):
        text = (
            "intro\n| ID | Task |\n|---|---|\n| T1 | first |\n\n"
            "between\n| A |\n| :-- |\n| x |\n"
        )
        self.assertEqual(
            common.tables(text),
            [[{"ID": "T1", "Task": "first"}], [{"A": "x"}]],
        )

    def test_lines_with_a_bar_but_no_ruler_are_not_a_table(self):
        self.assertEqual(common.tables("| alone |\n\n| a |\n| b |\n"), [])

    def test_an_escaped_bar_is_text_in_a_cell(self):
        text = "| A | B |\n|---|---|\n| `x \\| y` | ends \\|\n"
        self.assertEqual(
            common.tables(text), [[{"A": "`x | y`", "B": "ends |"}]]
        )

    def test_a_row_of_the_wrong_width_is_refused(self):
        with self.assertRaisesRegex(common.UsageError, "cells"):
            common.tables("| A | B |\n|---|---|\n| only |\n")


class TheParallelMap(unittest.TestCase):
    """Work done one at a time or at once gives the same results."""

    def test_the_results_keep_the_order_of_the_items(self):
        for jobs in (0, 1, 3):
            with self.subTest(jobs=jobs):
                found = common.in_parallel(
                    lambda item: item * 2, [3, 1, 2], jobs
                )
                self.assertEqual(found, [6, 2, 4])
