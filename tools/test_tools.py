"""Tests for the tools in this folder: python3 -B -m unittest tools.test_tools (run from the repository root)."""
import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import edit_text, ship, ship_release, t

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

    def test_the_python_flavour_runs_with_its_own_interpreter(self):
        self.assertEqual(t.FLAVOURS["python"], "python")
        self.assertEqual(t.INTERPRETERS, {"python": "python3.12"})
        self.assertEqual(t.run("python", False), 0)


def checks_json(*buckets):
    return json.dumps([{"name": f"job{i}", "bucket": bucket} for i, bucket in enumerate(buckets)])


class TheShip(unittest.TestCase):
    def test_a_skipped_check_does_not_block_a_merge_but_a_failed_or_pending_one_does(self):
        cases = {("pass", "skipping"): True, ("pass",): True, ("pass", "fail"): False, ("pass", "pending"): False,
                 ("pass", "cancel"): False, ("skipping",): False, (): False}
        for buckets, expected in cases.items():
            with self.subTest(buckets=buckets), mock.patch.object(ship, "run", return_value=checks_json(*buckets)):
                self.assertEqual(ship.check_state("b")[0], expected)

    def test_the_state_is_summarised_and_an_empty_answer_is_no_checks(self):
        with mock.patch.object(ship, "run", return_value=checks_json("pass", "skipping", "pass")):
            self.assertEqual(ship.check_state("b"), (True, "2 pass, 1 skipping"))
        with mock.patch.object(ship, "run", return_value=""):
            self.assertEqual(ship.check_state("b"), (False, "no checks"))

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
            return checks_json("fail") if "checks" in command else \
                {"rev-parse": "feature/x", "diff": "f"}.get(command[1], "https://example/pr/1")

        failed = subprocess.CompletedProcess([], 1, "fail\tx\n", "")
        with mock.patch.object(ship, "run", fake_run), mock.patch.object(ship.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(ship.Problem, "not merging"):
                ship.ship("t", "", False, True)
        self.assertNotIn(["gh", "pr"] + ["merge"], calls)

    def test_a_green_run_merges(self):
        calls = []

        def fake_run(command, capture=True, check=True):
            calls.append(command)
            return checks_json("pass", "skipping") if "checks" in command else \
                {"rev-parse": "feature/x", "diff": "f"}.get(command[1], "https://example/pr/1")

        passed = subprocess.CompletedProcess([], 0, "test\tpass\n", "")
        with mock.patch.object(ship, "run", fake_run), mock.patch.object(ship.subprocess, "run", return_value=passed):
            ship.ship("t", "", True, True)
        self.assertTrue(any(c[:3] == ["gh", "pr", "merge"] for c in calls))
        self.assertTrue(any(c[:2] == ["git", "pull"] for c in calls))

    def _ship_with_pull_requests(self, listed):
        """Run a green ship; `listed` is what `gh pr list --state open` answers. Returns the commands that were run."""
        calls = []

        def fake_run(command, capture=True, check=True):
            calls.append(command)
            if command[:3] == ["gh", "pr", "list"]:
                return listed
            return checks_json("pass") if "checks" in command else \
                {"rev-parse": "feature/x", "diff": "f"}.get(command[1], "https://example/pr/new")

        passed = subprocess.CompletedProcess([], 0, "test\tpass\n", "")
        with mock.patch.object(ship, "run", fake_run), mock.patch.object(ship.subprocess, "run", return_value=passed):
            ship.ship("t", "", True, True)
        return calls

    def test_an_open_pull_request_is_reused_and_is_the_one_checked_and_merged(self):
        calls = self._ship_with_pull_requests("https://example/pr/7")
        self.assertFalse(any(c[:3] == ["gh", "pr", "create"] for c in calls))
        merge = next(c for c in calls if c[:3] == ["gh", "pr", "merge"])
        self.assertEqual(merge[3], "https://example/pr/7")

    def test_no_open_pull_request_makes_a_new_one_even_if_an_old_one_is_closed(self):
        # a closed pull request for the same branch name must not be reused: its old failing checks would be read
        calls = self._ship_with_pull_requests("")
        self.assertTrue(any(c[:3] == ["gh", "pr", "create"] for c in calls))
        merge = next(c for c in calls if c[:3] == ["gh", "pr", "merge"])
        self.assertEqual(merge[3], "https://example/pr/new")

    def test_only_open_pull_requests_are_looked_for(self):
        calls = self._ship_with_pull_requests("")
        listing = next(c for c in calls if c[:3] == ["gh", "pr", "list"])
        self.assertIn("open", listing)


class TheShipRelease(unittest.TestCase):
    """The release chain, with every command faked: what runs, in what order, and that a failure stops before the tag."""

    def chain(self, flavour, fail_at=None, **options):
        calls = []

        def fake_run(command, cwd=ship_release.ROOT, capture=True):
            calls.append(" ".join(command))
            if fail_at and fail_at in " ".join(command):
                raise ship_release.Problem("boom")
            return "abc123"

        def fake_ship(title, body, stage_all, merge):
            calls.append(f"ship {title} merge={merge}")
            if fail_at == "ship":
                raise ship.Problem("a check failed")

        def fake_wait(workflow, sha, *args, **kwargs):
            calls.append(f"wait {workflow}")
            if fail_at and fail_at in calls[-1]:
                raise ship_release.Problem("boom")

        settings = dict(first=False, dry_run=False, install=True)
        settings.update(options)
        with mock.patch.object(ship_release, "run", fake_run), mock.patch.object(ship_release, "check_start"), \
                mock.patch.object(ship_release.ship, "ship", fake_ship), mock.patch.object(ship_release, "wait_for_run", fake_wait):
            try:
                ship_release.ship_release(flavour, "1.2.3", **settings)
                error = None
            except (ship_release.Problem, ship.Problem) as problem:
                error = problem
        return calls, error

    def test_every_flavour_runs_the_same_chain_and_waits_for_its_release_workflow(self):
        for flavour, tag, title, workflow in (("bash", "v1.2.3", "Bash", "release.yml"),
                                              ("docker", "dockerfile-v1.2.3", "Dockerfile", "dockerfile-release.yml"),
                                              ("docker-compose", "compose-v1.2.3", "Compose", "docker-compose-release.yml"),
                                              ("python", "python-v1.2.3", "Python", "python-release.yml")):
            with self.subTest(flavour=flavour):
                calls, error = self.chain(flavour)
                self.assertIsNone(error)
                self.assertEqual([c for c in calls if not c.startswith("git rev-parse")], [
                    f"git checkout -q -b release/{tag}", "make bump VERSION=1.2.3",
                    f"ship {title} checker 1.2.3: bump and CHANGELOG merge=True", f"make release TAG={tag}",
                    f"wait {workflow}", "make plugin-install"])

    def test_a_failure_stops_the_chain_before_the_tag(self):
        for failing in ("make bump", "ship"):
            with self.subTest(failing=failing):
                calls, error = self.chain("bash", fail_at=failing)
                self.assertIsNotNone(error)
                self.assertNotIn("make release TAG=v1.2.3", calls)

    def test_a_failed_release_leaves_the_plugin_alone(self):
        calls, error = self.chain("docker", fail_at="make release")
        self.assertIsNotNone(error)
        self.assertNotIn("make plugin-install", calls)

    def test_first_and_no_install_are_passed_on(self):
        calls, _ = self.chain("docker", first=True, install=False)
        self.assertIn("make bump VERSION=1.2.3 FIRST=--first", calls)
        self.assertNotIn("make plugin-install", calls)

    def test_a_dry_run_changes_nothing(self):
        calls, error = self.chain("bash", dry_run=True)
        self.assertIsNone(error)
        self.assertEqual(len(calls), 1)
        self.assertIn("--dry-run", calls[0])
        self.assertNotIn("checkout", " ".join(calls))

    def test_it_refuses_to_start_off_main_with_changes_or_behind_origin(self):
        cases = (["feature/x"], ["main", " M file"], ["main", "", "", "aaa", "bbb"])
        for answers in cases:
            queue = iter(answers)
            with self.subTest(answers=answers), mock.patch.object(ship_release, "run", lambda command, **kw: next(queue, "")):
                with self.assertRaises(ship_release.Problem):
                    ship_release.check_start()
        queue = iter(["main", "", "", "aaa", "aaa"])
        with mock.patch.object(ship_release, "run", lambda command, **kw: next(queue)):
            ship_release.check_start()

    def test_it_waits_for_a_run_to_appear_then_for_it_to_end(self):
        answers = iter(["[]", "[]", '[{"databaseId": 7}]'])
        watched = subprocess.CompletedProcess([], 0, "ok", "")
        with mock.patch.object(ship_release, "run", lambda command, **kw: next(answers)), \
                mock.patch.object(ship_release.subprocess, "run", return_value=watched) as watch, \
                mock.patch.object(ship_release.time, "sleep") as sleep:
            ship_release.wait_for_run("ci.yml", "abc", attempts=5, pause=1)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(watch.call_args[0][0], ["gh", "run", "watch", "7", "--exit-status"])

    def test_a_run_that_never_appears_or_fails_is_a_problem(self):
        with mock.patch.object(ship_release, "run", return_value="[]"), mock.patch.object(ship_release.time, "sleep"):
            with self.assertRaisesRegex(ship_release.Problem, "no ci.yml run appeared"):
                ship_release.wait_for_run("ci.yml", "abc", attempts=2, pause=1)
        failed = subprocess.CompletedProcess([], 1, "step failed", "")
        with mock.patch.object(ship_release, "run", return_value='[{"databaseId": 7}]'), \
                mock.patch.object(ship_release.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(ship_release.Problem, "did not succeed"):
                ship_release.wait_for_run("ci.yml", "abc")

    def test_the_command_line_reports_a_problem_without_a_traceback(self):
        with mock.patch.object(ship_release, "ship_release", side_effect=ship_release.Problem("no")):
            self.assertEqual(ship_release.main(["--flavour", "bash", "--version", "1.2.3"]), 1)
        with mock.patch.object(ship_release, "ship_release") as chain:
            self.assertEqual(ship_release.main(["--flavour", "docker", "--version", "1.2.3", "--first", "--no-install"]), 0)
        chain.assert_called_once_with("docker", "1.2.3", True, False, False)


if __name__ == "__main__":
    unittest.main()
