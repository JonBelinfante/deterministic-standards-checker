"""tools/changelog_check.py (AC18): which changed files need a changelog entry, with git faked."""
import unittest
from unittest import mock

from tools import changelog_check as check


class TheRule(unittest.TestCase):
    def test_a_golden_change_with_its_changelog_passes(self):
        self.assertEqual(check.problems(["bash/testdata/golden/BSH-QUO-001/fail/a.sh", "bash/CHANGELOG.md"]), [])

    def test_a_golden_change_without_its_changelog_fails_and_names_the_flavour(self):
        found = check.problems(["docker/testdata/golden/DKF-RUN-001/fail/a.Dockerfile", "bash/CHANGELOG.md"])
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("docker: 1 golden file(s) changed"))

    def test_each_flavour_needs_its_own_changelog(self):
        changed = ["bash/testdata/golden/x", "docker-compose/testdata/golden/y", "bash/CHANGELOG.md"]
        self.assertEqual([line.split(":")[0] for line in check.problems(changed)], ["docker-compose"])

    def test_a_change_outside_the_golden_folders_needs_nothing(self):
        self.assertEqual(check.problems(["bash/bashcheck/cli.py", "bash/testdata/comfort/hello.sh", "README.md"]), [])

    def test_the_python_flavour_has_its_own_changelog(self):
        found = check.problems(["python/testdata/golden/PYT-DOC-001/fail/a.py", "bash/CHANGELOG.md"])
        self.assertEqual([line.split(":")[0] for line in found], ["python"])
        self.assertEqual(check.problems(["python/testdata/golden/PYT-DOC-001/fail/a.py", "python/CHANGELOG.md"]), [])

    def test_a_flavour_whose_name_starts_like_another_is_not_confused(self):
        self.assertEqual(check.problems(["docker-compose/testdata/golden/y", "docker-compose/CHANGELOG.md"]), [])


class TheCommand(unittest.TestCase):
    def _run(self, changed):
        done = mock.Mock(returncode=0, stdout="\n".join(changed), stderr="")
        with mock.patch.object(check.subprocess, "run", return_value=done):
            return check.main(["--base", "origin/main"])

    def test_exit_zero_when_every_change_has_its_entry(self):
        self.assertEqual(self._run(["bash/testdata/golden/a", "bash/CHANGELOG.md"]), 0)

    def test_exit_one_when_an_entry_is_missing(self):
        self.assertEqual(self._run(["bash/testdata/golden/a"]), 1)

    def test_exit_two_when_git_fails(self):
        done = mock.Mock(returncode=128, stdout="", stderr="fatal: bad revision")
        with mock.patch.object(check.subprocess, "run", return_value=done):
            self.assertEqual(check.main([]), 2)


if __name__ == "__main__":
    unittest.main()
