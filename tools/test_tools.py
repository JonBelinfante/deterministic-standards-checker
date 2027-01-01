# python-kind: test
"""Tests for the tools in this folder.

Run them from the repository root:
python3 -B -m unittest tools.test_tools
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import edit_text, ship, ship_release
from tools import t as test_runner
from tools.agent_tools import events


def load_tests(
    loader: unittest.TestLoader, tests: unittest.TestSuite, pattern: str
) -> unittest.TestSuite:
    """Turn the event log off, because the tools write to it.

    Args:
        loader: The loader that found this module.
        tests: The tests of this module.
        pattern: The pattern of the file names being loaded.

    Returns:
        The tests of this module.
    """
    os.environ[events.OFF] = "1"
    return tests

ENCODING = "utf-8"
NO_CHECKS = "no checks reported"
LATER = "https://example/pr/1"
VERSION = "1.2.3"
INSTALL = "make plugin-install"
RELEASE_TAG = "make release TAG=v1.2.3"
DRIVER = "tools.ship"


class TheEdit(unittest.TestCase):
    def test_one_replacement(self):
        self.assertEqual(edit_text.apply("a b c", [["b", "X"]]),
                         ("a X c", 1))

    def test_missing_ambiguous_and_empty_are_refused(self):
        cases = (("a", ["z", "y"]), ("aa", ["a", "b"]), ("a", ["", "b"]))
        for text, pair in cases:
            with self.assertRaises(edit_text.RefusedError):
                edit_text.apply(text, [pair])

    def test_all_replaces_every_occurrence(self):
        found = edit_text.apply("aa", [["a", "b"]], replace_all=True)
        self.assertEqual(found, ("bb", 2))

    def test_a_batch_is_all_or_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.txt"
            path.write_text("one two", encoding=ENCODING)
            pairs = Path(folder) / "p.json"
            pairs.write_text('[["one", "1"], ["missing", "x"]]',
                             encoding=ENCODING)
            code = edit_text.main([str(path), "--json", str(pairs)])
            self.assertEqual(code, 1)
            self.assertEqual(path.read_text(encoding=ENCODING), "one two")
            self.assertEqual(edit_text.main([str(path), "two", "2"]), 0)
            self.assertEqual(path.read_text(encoding=ENCODING), "one 2")

    def test_a_missing_file_is_refused(self):
        self.assertEqual(edit_text.main(["/no/such/file", "a", "b"]), 1)

    def test_pairs_can_come_from_standard_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.txt"
            path.write_text("one", encoding=ENCODING)
            with (
                mock.patch.object(edit_text.sys, "stdin", new=mock.Mock()),
                mock.patch.object(edit_text.json, "load",
                                  return_value=[["one", "1"]]),
            ):
                code = edit_text.main([str(path), "--json", "-"])
            self.assertEqual(code, 0)
            self.assertEqual(path.read_text(encoding=ENCODING), "1")


class TheTestSummary(unittest.TestCase):
    RULE = "=" * 70
    DASHES = "-" * 70
    OUTPUT = (
        f"F\n{RULE}\nFAIL: test_x (tests.test_a.A)\n{DASHES}\n"
        'Traceback (most recent call last):\n  File "x.py", line 1\n'
        f"AssertionError: 1 != 2\n\n{DASHES}\nRan 5 tests in 0.1s\n\n"
        "FAILED (failures=1)\n"
    )

    def test_only_the_failures_and_the_summary_are_kept(self):
        self.assertEqual(
            test_runner.summarise(self.OUTPUT),
            ["FAIL: test_x (tests.test_a.A)", "    AssertionError: 1 != 2",
             "Ran 5 tests in 0.1s", "FAILED (failures=1)"])

    def test_a_pass_is_two_lines(self):
        self.assertEqual(
            test_runner.summarise("Ran 3 tests in 0.0s\n\nOK\n"),
            ["Ran 3 tests in 0.0s", "OK"])

    def test_usage_errors(self):
        self.assertEqual(test_runner.main([]), 2)
        self.assertEqual(test_runner.main(["cobol"]), 2)
        self.assertEqual(test_runner.main(["bash", "--coverage"]), 2)

    def test_the_python_flavour_uses_its_own_interpreter(self):
        self.assertEqual(test_runner.FLAVOURS["python"], "python")
        self.assertEqual(test_runner.INTERPRETERS,
                         {"java": "python3.12", "markdown": "python3.12",
                          "python": "python3.12"})
        self.assertEqual(test_runner.run("python", coverage=False), 0)


def checks_json(*buckets: str) -> str:
    """Write what `gh pr checks --json` prints for some check results.

    Args:
        *buckets: The result of each check.

    Returns:
        The JSON text.
    """
    return json.dumps([{"name": f"job{index}", "bucket": bucket}
                       for index, bucket in enumerate(buckets)])


def finished(code: int, out: str) -> subprocess.CompletedProcess[str]:
    """Make the result of a finished command.

    Args:
        code: The exit code.
        out: What it printed.

    Returns:
        The finished process.
    """
    return subprocess.CompletedProcess([], code, out, "")


class TheShip(unittest.TestCase):
    def test_a_skipped_check_does_not_block_but_a_failed_one_does(self):
        cases = {("pass", "skipping"): True, ("pass",): True,
                 ("pass", "fail"): False, ("pass", "pending"): False,
                 ("pass", "cancel"): False, ("skipping",): False,
                 (): False}
        for buckets, expected in cases.items():
            with (
                self.subTest(buckets=buckets),
                mock.patch.object(ship, "run",
                                  return_value=checks_json(*buckets)),
            ):
                self.assertEqual(ship.check_state("b")[0], expected)

    def test_the_state_is_summarised_and_empty_is_no_checks(self):
        listing = checks_json("pass", "skipping", "pass")
        with mock.patch.object(ship, "run", return_value=listing):
            self.assertEqual(ship.check_state("b"),
                             (True, "2 pass, 1 skipping"))
        with mock.patch.object(ship, "run", return_value=""):
            self.assertEqual(ship.check_state("b"), (False, "no checks"))

    def test_it_waits_while_no_check_is_reported_then_reports_none(self):
        empty = subprocess.CompletedProcess([], 1, "", NO_CHECKS)
        with (
            mock.patch.object(ship.subprocess, "run", return_value=empty),
            mock.patch.object(ship.time, "sleep") as sleep,
            self.assertRaisesRegex(ship.ShipError, "no checks were"),
        ):
            ship.wait_for_checks("b", attempts=3, pause=1)
        self.assertEqual(sleep.call_count, 2)

    def test_it_returns_once_a_check_is_reported(self):
        answers = iter([finished(1, ""), finished(0, "test\tpass\n")])
        with (
            mock.patch.object(ship.subprocess, "run",
                              lambda *args, **kwargs: next(answers)),
            mock.patch.object(ship.time, "sleep"),
        ):
            watched = ship.wait_for_checks("b", attempts=3, pause=1)
        self.assertEqual(watched.returncode, 0)

    def test_it_refuses_to_run_on_main(self):
        with (
            mock.patch.object(ship, "run", return_value="main"),
            self.assertRaises(ship.ShipError),
        ):
            ship.ship("t", "", stage_all=False, merge_it=False)

    def test_it_refuses_unstaged_changes_without_all(self):
        answers = iter(["feature/x", "", " M file"])
        with (
            mock.patch.object(ship, "run",
                              lambda command, **kwargs: next(answers)),
            self.assertRaisesRegex(ship.ShipError, "nothing is staged"),
        ):
            ship.ship("t", "", stage_all=False, merge_it=False)

    def fake_run(self, calls: list[list[str]], *, listed: str = LATER,
                 buckets: tuple[str, ...] = ("pass",)):
        """Make a stand-in for `ship.run` that records each command.

        Args:
            calls: Where the commands are recorded.
            listed: What `gh pr list` answers.
            buckets: The results of the checks.

        Returns:
            The stand-in function.
        """
        answers = {"rev-parse": "feature/x", "diff": "f"}

        def fake(command, *, capture=True, check=True):
            calls.append(command)
            if command[:3] == ["gh", "pr", "list"]:
                return listed
            if "checks" in command:
                return checks_json(*buckets)
            return answers.get(command[1], LATER)

        return fake

    def ship_it(self, calls, *, code=0, **options):
        """Run a whole ship with the commands faked.

        Args:
            calls: Where the commands are recorded.
            code: The exit code of the watch of the checks.
            **options: What `fake_run` takes.
        """
        watched = finished(code, "test\tpass\n" if code == 0 else "fail\tx\n")
        with (
            mock.patch.object(ship, "run", self.fake_run(calls, **options)),
            mock.patch.object(ship.subprocess, "run", return_value=watched),
            mock.patch.object(ship.time, "sleep"),
        ):
            ship.ship("t", "", stage_all=True, merge_it=True)

    def test_a_failed_check_stops_before_the_merge(self):
        calls: list[list[str]] = []
        with self.assertRaisesRegex(ship.ShipError, "not merging"):
            self.ship_it(calls, buckets=("fail",))
        self.assertNotIn(["gh", "pr", "merge"], [call[:3] for call in calls])

    def test_a_green_run_merges(self):
        calls: list[list[str]] = []
        self.ship_it(calls, buckets=("pass", "skipping"))
        self.assertTrue(any(call[:3] == ["gh", "pr", "merge"]
                            for call in calls))
        self.assertTrue(any(call[:2] == ["git", "pull"]
                            for call in calls))

    def test_an_open_pull_request_is_reused_and_merged(self):
        calls: list[list[str]] = []
        self.ship_it(calls, listed="https://example/pr/7")
        self.assertFalse(any(call[:3] == ["gh", "pr", "create"]
                             for call in calls))
        merge = next(call for call in calls
                     if call[:3] == ["gh", "pr", "merge"])
        self.assertEqual(merge[3], "https://example/pr/7")

    def test_no_open_pull_request_makes_a_new_one(self):
        # A closed pull request for the same branch name must not be
        # reused: its old failing checks would be read.
        calls: list[list[str]] = []
        self.ship_it(calls, listed="")
        self.assertTrue(any(call[:3] == ["gh", "pr", "create"]
                            for call in calls))

    def test_only_open_pull_requests_are_looked_for(self):
        calls: list[list[str]] = []
        self.ship_it(calls, listed="")
        listing = next(call for call in calls
                       if call[:3] == ["gh", "pr", "list"])
        self.assertIn("open", listing)

    def test_the_command_line_reports_a_failure(self):
        with (
            mock.patch.object(ship, "ship",
                              side_effect=ship.ShipError("no")),
            mock.patch.object(ship.sys, "stderr", new=mock.Mock()),
        ):
            self.assertEqual(ship.main(["-m", "t"]), 1)
        with mock.patch.object(ship, "ship") as shipped:
            self.assertEqual(ship.main(["-m", "t", "--all", "--merge"]), 0)
        shipped.assert_called_once_with("t", "", stage_all=True, merge_it=True)

    def test_a_run_that_fails_is_refused(self):
        with self.assertRaises(ship.ShipError):
            ship.run(["python3", "-c", "raise SystemExit(3)"])
        self.assertEqual(ship.run(["python3", "-c", "print('x')"]), "x")
        self.assertEqual(
            ship.run(["python3", "-c", "raise SystemExit(3)"],
                     check=False), "")


class TheSettling(unittest.TestCase):
    def settle(self, *readings):
        """Settle on checks that give these readings in turn.

        Args:
            *readings: What each reading of the checks answers.

        Returns:
            What `ship.settled_state` returns.
        """
        with (
            mock.patch.object(ship, "wait_for_checks"),
            mock.patch.object(ship, "check_state", side_effect=readings),
            mock.patch.object(ship.time, "sleep"),
        ):
            return ship.settled_state("b", attempts=2, pause=1)

    def test_a_check_registered_late_is_waited_for(self):
        early = (True, "2 pass")
        pending = (False, "1 pending, 2 pass")
        done = (True, "3 pass")
        self.assertEqual(self.settle(early, pending, done, done), done)

    def test_checks_that_never_settle_have_not_passed(self):
        early = (True, "2 pass")
        later = (True, "3 pass")
        self.assertEqual(self.settle(early, later, early, later),
                         (False, "3 pass"))


class TheShipRelease(unittest.TestCase):
    """The release chain, with every command faked.

    What runs, in what order, and that a failure stops before the tag.
    """

    def chain(self, flavour: str, fail_at: str = "", **options):
        """Run the chain with each command recorded.

        Args:
            flavour: The flavour to release.
            fail_at: Words in the command that should fail.
            **options: Changes to `first`, `dry` and `install`.

        Returns:
            The recorded commands and the error, if any.
        """
        calls: list[str] = []

        def fake_run(command, *, cwd=ship_release.ROOT, capture=True):
            joined = " ".join(command)
            title = command[5] if DRIVER in command else ""
            calls.append(f"ship {title}" if DRIVER in command else joined)
            if fail_at and fail_at in calls[-1]:
                raise ship_release.ShipReleaseError("boom")
            return "abc123"

        def fake_wait(workflow, sha, *args, **kwargs):
            calls.append(f"wait {workflow}")

        settings = {"first": False, "dry": False, "install": True,
                    **options}
        error = None
        with (
            mock.patch.object(ship_release, "run", fake_run),
            mock.patch.object(ship_release, "check_start"),
            mock.patch.object(ship_release, "wait_for_run", fake_wait),
        ):
            try:
                ship_release.ship_release(flavour, VERSION, **settings)
            except ship_release.ShipReleaseError as problem:
                error = problem
        return calls, error

    def test_every_flavour_runs_the_same_chain(self):
        cases = (("bash", "v1.2.3", "Bash", "release.yml"),
                 ("docker", "dockerfile-v1.2.3", "Dockerfile",
                  "dockerfile-release.yml"),
                 ("docker-compose", "compose-v1.2.3", "Compose",
                  "docker-compose-release.yml"),
                 ("java", "java-v1.2.3", "Java", "java-release.yml"),
                 ("markdown", "markdown-v1.2.3", "Markdown",
                  "markdown-release.yml"),
                 ("python", "python-v1.2.3", "Python",
                  "python-release.yml"))
        for flavour, tag, title, workflow in cases:
            with self.subTest(flavour=flavour):
                calls, error = self.chain(flavour)
                self.assertIsNone(error)
                shown = [call for call in calls
                         if not call.startswith("git rev-parse")]
                self.assertEqual(shown, [
                    f"git checkout -q -b release/{tag}",
                    "make bump VERSION=1.2.3",
                    f"ship {title} checker 1.2.3: bump and CHANGELOG",
                    f"make release TAG={tag}", f"wait {workflow}",
                    INSTALL])

    def test_a_failure_stops_the_chain_before_the_tag(self):
        for failing in ("make bump", "ship"):
            with self.subTest(failing=failing):
                calls, error = self.chain("bash", fail_at=failing)
                self.assertIsNotNone(error)
                self.assertNotIn(RELEASE_TAG, calls)

    def test_a_failed_release_leaves_the_plugin_alone(self):
        calls, error = self.chain("docker", fail_at="make release")
        self.assertIsNotNone(error)
        self.assertNotIn(INSTALL, calls)

    def test_first_and_no_install_are_passed_on(self):
        calls, _ = self.chain("docker", first=True, install=False)
        self.assertIn("make bump VERSION=1.2.3 FIRST=--first", calls)
        self.assertNotIn(INSTALL, calls)

    def test_a_dry_run_changes_nothing(self):
        calls, error = self.chain("bash", dry=True)
        self.assertIsNone(error)
        self.assertEqual(len(calls), 1)
        self.assertIn("--dry-run", calls[0])
        self.assertNotIn("checkout", " ".join(calls))

    def test_a_dry_run_of_a_first_release_says_so(self):
        calls, _ = self.chain("bash", dry=True, first=True)
        self.assertIn("--first", calls[0])

    def test_it_refuses_to_start_off_main_or_with_changes_or_behind(self):
        cases = (["feature/x"], ["main", " M file"],
                 ["main", "", "", "aaa", "bbb"])
        for answers in cases:
            queue = iter(answers)
            with (
                self.subTest(answers=answers),
                mock.patch.object(ship_release, "run",
                                  lambda command, **kw: next(queue, "")),
                self.assertRaises(ship_release.ShipReleaseError),
            ):
                ship_release.check_start()
        queue = iter(["main", "", "", "aaa", "aaa"])
        with mock.patch.object(ship_release, "run",
                               lambda command, **kw: next(queue)):
            ship_release.check_start()

    def test_it_waits_for_a_run_to_appear_then_for_it_to_end(self):
        answers = iter(["[]", "[]", '[{"databaseId": 7}]'])
        with (
            mock.patch.object(ship_release, "run",
                              lambda command, **kw: next(answers)),
            mock.patch.object(ship_release.subprocess, "run",
                              return_value=finished(0, "ok")) as watch,
            mock.patch.object(ship_release.time, "sleep") as sleep,
        ):
            ship_release.wait_for_run("ci.yml", "abc", attempts=5, pause=1)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(watch.call_args[0][0],
                         ["gh", "run", "watch", "7", "--exit-status"])

    def test_a_run_that_never_appears_or_fails_is_a_problem(self):
        with (
            mock.patch.object(ship_release, "run", return_value="[]"),
            mock.patch.object(ship_release.time, "sleep"),
            self.assertRaisesRegex(ship_release.ShipReleaseError,
                                   "no ci.yml run appeared"),
        ):
            ship_release.wait_for_run("ci.yml", "abc", attempts=2, pause=1)
        with (
            mock.patch.object(ship_release, "run",
                              return_value='[{"databaseId": 7}]'),
            mock.patch.object(ship_release.subprocess, "run",
                              return_value=finished(1, "step failed")),
            self.assertRaisesRegex(ship_release.ShipReleaseError,
                                   "did not succeed"),
        ):
            ship_release.wait_for_run("ci.yml", "abc")

    def test_a_failed_watch_keeps_what_it_said_on_stderr(self):
        failed = subprocess.CompletedProcess([], 1, "", "HTTP 502")
        with (
            mock.patch.object(ship_release, "run",
                              return_value='[{"databaseId": 7}]'),
            mock.patch.object(ship_release.subprocess, "run",
                              return_value=failed),
            self.assertRaisesRegex(ship_release.ShipReleaseError,
                                   "HTTP 502"),
        ):
            ship_release.wait_for_run("ci.yml", "abc")

    def test_a_command_that_fails_is_refused(self):
        with self.assertRaises(ship_release.ShipReleaseError):
            ship_release.run(["python3", "-c", "raise SystemExit(3)"])
        with self.assertRaises(ship_release.ShipReleaseError):
            ship_release.run(["python3", "-c", "raise SystemExit(3)"],
                             capture=False)
        self.assertEqual(
            ship_release.run(["python3", "-c", "print('x')"]), "x")

    def test_the_command_line_reports_a_problem_without_a_traceback(self):
        error = ship_release.ShipReleaseError("no")
        with (
            mock.patch.object(ship_release, "ship_release",
                              side_effect=error),
            mock.patch.object(ship_release.sys, "stderr",
                              new=mock.Mock()),
        ):
            code = ship_release.main(["--flavour", "bash", "--version",
                                      VERSION])
        self.assertEqual(code, 1)
        with mock.patch.object(ship_release, "ship_release") as chain:
            code = ship_release.main(["--flavour", "docker", "--version",
                                      VERSION, "--first", "--no-install"])
        self.assertEqual(code, 0)
        chain.assert_called_once_with("docker", VERSION, first=True,
                                      dry=False, install=False)
