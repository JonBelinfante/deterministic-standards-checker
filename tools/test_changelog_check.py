# python-kind: test
"""tools/changelog_check.py (AC18).

Which changed files need a changelog entry, with git faked.
"""

from __future__ import annotations

import unittest
from unittest import mock

from tools import changelog_check as check

GOLDEN = "testdata/golden"
BASH_GOLDEN = f"bash/{GOLDEN}/BSH-QUO-001/fail/a.sh"
PYTHON_GOLDEN = f"python/{GOLDEN}/PYT-DOC-001/fail/a.py"
BASH_LOG = "bash/CHANGELOG.md"
PYTHON_LOG = "python/CHANGELOG.md"
BASE = ["--base", "origin/main"]


class TheRule(unittest.TestCase):
    def test_a_golden_change_with_its_changelog_passes(self):
        self.assertEqual(check.problems([BASH_GOLDEN, BASH_LOG]), [])

    def test_a_golden_change_without_its_changelog_names_the_flavour(self):
        found = check.problems(
            [f"docker/{GOLDEN}/DKF-RUN-001/fail/a.Dockerfile", BASH_LOG])
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("docker: 1 golden file(s)"))

    def test_each_flavour_needs_its_own_changelog(self):
        changed = [f"bash/{GOLDEN}/x", f"docker-compose/{GOLDEN}/y",
                   BASH_LOG]
        self.assertEqual(
            [line.split(":")[0] for line in check.problems(changed)],
            ["docker-compose"])

    def test_a_change_outside_the_golden_folders_needs_nothing(self):
        changed = ["bash/bashcheck/cli.py", "bash/testdata/comfort/hello.sh",
                   "README.md"]
        self.assertEqual(check.problems(changed), [])

    def test_the_python_flavour_has_its_own_changelog(self):
        found = check.problems([PYTHON_GOLDEN, BASH_LOG])
        self.assertEqual([line.split(":")[0] for line in found], ["python"])
        self.assertEqual(check.problems([PYTHON_GOLDEN, PYTHON_LOG]), [])

    def test_the_java_flavour_has_its_own_changelog(self):
        golden = f"java/{GOLDEN}/JAV-DOC-001/fail/A.java"
        found = check.problems([golden, BASH_LOG])
        self.assertEqual([line.split(":")[0] for line in found], ["java"])
        self.assertEqual(check.problems([golden, "java/CHANGELOG.md"]), [])

    def test_the_markdown_flavour_has_its_own_changelog(self):
        golden = f"markdown/{GOLDEN}/MKD-FILE-003/fail/a.md"
        found = check.problems([golden, BASH_LOG])
        self.assertEqual([line.split(":")[0] for line in found], ["markdown"])
        self.assertEqual(
            check.problems([golden, "markdown/CHANGELOG.md"]), [])

    def test_a_flavour_whose_name_starts_like_another_is_not_confused(self):
        changed = [f"docker-compose/{GOLDEN}/y", "docker-compose/CHANGELOG.md"]
        self.assertEqual(check.problems(changed), [])


class TheCommand(unittest.TestCase):
    def run_with(self, changed: list[str]) -> int:
        """Run the command with git answering with some changed files.

        Args:
            changed: The paths that git reports.

        Returns:
            The exit code.
        """
        done = mock.Mock(returncode=0, stdout="\n".join(changed), stderr="")
        with mock.patch.object(check.subprocess, "run", return_value=done):
            return check.main(BASE)

    def test_exit_zero_when_every_change_has_its_entry(self):
        self.assertEqual(
            self.run_with([f"bash/{GOLDEN}/a", BASH_LOG]), 0)

    def test_exit_one_when_an_entry_is_missing(self):
        self.assertEqual(self.run_with([f"bash/{GOLDEN}/a"]), 1)

    def test_exit_two_when_git_fails(self):
        done = mock.Mock(returncode=128, stdout="",
                         stderr="fatal: bad revision")
        with mock.patch.object(check.subprocess, "run", return_value=done):
            self.assertEqual(check.main([]), 2)

    def test_git_that_says_nothing_is_still_a_failure(self):
        done = mock.Mock(returncode=1, stdout="", stderr="")
        with (
            mock.patch.object(check.subprocess, "run", return_value=done),
            self.assertRaises(RuntimeError),
        ):
            check.changed_files("origin/main")
