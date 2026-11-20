"""Tests for the tools in this folder: python3 -B -m unittest tools.test_tools (run from the repository root)."""
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import edit_text, ship, t

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TheEdit(unittest.TestCase):
    def test_one_replacement(self):
        self.assertEqual(edit_text.apply("a b c", [["b", "X"]]), ("a X c", 1))

    def test_missing_ambiguous_and_empty_are_refused(self):
        for text, pair in (("a", ["z", "y"]), ("aa", ["a", "b"]), ("a", ["", "b"])):
            with self.assertRaises(edit_text.Refused):
                edit_text.apply(text, [pair])

    def test_all_replaces_every_occurrence(self):
        self.assertEqual(edit_text.apply("aa", [["a", "b"]], True), ("bb", 2))

    def test_a_batch_is_all_or_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "f.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("one two")
            pairs = os.path.join(folder, "p.json")
            with open(pairs, "w", encoding="utf-8") as f:
                f.write('[["one", "1"], ["missing", "x"]]')
            self.assertEqual(edit_text.main([path, "--json", pairs]), 1)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "one two")
            self.assertEqual(edit_text.main([path, "two", "2"]), 0)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "one 2")

    def test_a_missing_file_is_refused(self):
        self.assertEqual(edit_text.main(["/no/such/file", "a", "b"]), 1)


class TheTestSummary(unittest.TestCase):
    OUTPUT = ("F\n======================================================================\n"
              "FAIL: test_x (tests.test_a.A)\n----------------------------------------------------------------------\n"
              "Traceback (most recent call last):\n  File \"x.py\", line 1\nAssertionError: 1 != 2\n\n"
              "----------------------------------------------------------------------\nRan 5 tests in 0.1s\n\nFAILED (failures=1)\n")

    def test_only_the_failures_and_the_summary_are_kept(self):
        self.assertEqual(t.summarise(self.OUTPUT), ["FAIL: test_x (tests.test_a.A)", "    AssertionError: 1 != 2",
                                                    "Ran 5 tests in 0.1s", "FAILED (failures=1)"])

    def test_a_pass_is_two_lines(self):
        self.assertEqual(t.summarise("Ran 3 tests in 0.0s\n\nOK\n"), ["Ran 3 tests in 0.0s", "OK"])

    def test_usage_errors(self):
        self.assertEqual(t.main([]), 2)
        self.assertEqual(t.main(["java"]), 2)
        self.assertEqual(t.main(["bash", "--coverage"]), 2)


class TheShip(unittest.TestCase):
    def test_it_waits_while_no_check_is_reported_then_reports_none(self):
        empty = subprocess.CompletedProcess([], 1, "", "no checks reported")
        with mock.patch.object(ship.subprocess, "run", return_value=empty), mock.patch.object(ship.time, "sleep") as sleep:
            with self.assertRaisesRegex(ship.Problem, "no checks were reported"):
                ship.wait_for_checks("b", attempts=3, pause=1)
        self.assertEqual(sleep.call_count, 2)

    def test_it_returns_once_a_check_is_reported(self):
        answers = iter([subprocess.CompletedProcess([], 1, "", ""), subprocess.CompletedProcess([], 0, "test\tpass\n", "")])
        with mock.patch.object(ship.subprocess, "run", lambda *a, **k: next(answers)), mock.patch.object(ship.time, "sleep"):
            self.assertEqual(ship.wait_for_checks("b", attempts=3, pause=1).returncode, 0)

    def test_it_refuses_to_run_on_main(self):
        with mock.patch.object(ship, "run", return_value="main"):
            with self.assertRaises(ship.Problem):
                ship.ship("t", "", False, False)

    def test_it_refuses_unstaged_changes_without_all(self):
        answers = iter(["feature/x", "", " M file"])
        with mock.patch.object(ship, "run", lambda command, **kw: next(answers)):
            with self.assertRaisesRegex(ship.Problem, "nothing is staged"):
                ship.ship("t", "", False, False)

    def test_a_failed_check_stops_before_the_merge(self):
        calls = []

        def fake_run(command, capture=True, check=True):
            calls.append(command[:2])
            return {"rev-parse": "feature/x", "diff": "f"}.get(command[1], "https://example/pr/1")

        failed = subprocess.CompletedProcess([], 1, "fail\tx\n", "")
        with mock.patch.object(ship, "run", fake_run), mock.patch.object(ship.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(ship.Problem, "not merging"):
                ship.ship("t", "", False, True)
        self.assertNotIn(["gh", "pr"] + ["merge"], calls)

    def test_a_green_run_merges(self):
        calls = []

        def fake_run(command, capture=True, check=True):
            calls.append(command)
            return {"rev-parse": "feature/x", "diff": "f"}.get(command[1], "https://example/pr/1")

        passed = subprocess.CompletedProcess([], 0, "test\tpass\n", "")
        with mock.patch.object(ship, "run", fake_run), mock.patch.object(ship.subprocess, "run", return_value=passed):
            ship.ship("t", "", True, True)
        self.assertTrue(any(c[:3] == ["gh", "pr", "merge"] for c in calls))
        self.assertTrue(any(c[:2] == ["git", "pull"] for c in calls))


if __name__ == "__main__":
    unittest.main()
