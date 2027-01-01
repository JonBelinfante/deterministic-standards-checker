# python-kind: test
"""Tests of the options of gate that leave out a check."""

from __future__ import annotations

import contextlib
import io
import json

from tools.agent_tools import common, gate
from tools.agent_tools.tests.test_gate import (
    COMPOSE, COVERED, PASSING, UNCOVERED, Fixture,
)


class TheScopedRun(Fixture):
    """The options that leave out a check that adds nothing."""

    changed = ""
    git_code = 0

    def setUp(self):
        super().setUp()
        self.ran = []
        self._patch(common, "run", self._answer)

    def _answer(self, command, cwd, seconds):
        self.ran.append(list(command))
        if command[0] == "git":
            listing = "" if "ls-files" in command else self.changed
            return common.Done(self.git_code, listing)
        if "py-branch" in command:
            return common.Done(0, "pkg.X: 5 tests, 0.1s\n" + COVERED)
        return common.Done(0, PASSING)

    def _refuse_git(self, command, cwd, seconds):
        if command[0] == "git":
            raise common.CannotRunError("no git")
        return common.Done(0, "pkg.X: 5 tests, 0.1s\n" + COVERED)

    def _report(self, *arguments):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gate.main([COMPOSE, "test", "branch", "docs", *arguments])
        gates = json.loads(out.getvalue())["gates"]
        return code, {item["gate"]: item for item in gates}

    def test_samples_and_text_alone_skip_the_test_and_branch_gates(self):
        self.changed = f"{COMPOSE}/testdata/golden/R/fail/a.yaml\nREADME.md\n"
        code, found = self._report("--since", "main")
        self.assertEqual(code, 0)
        self.assertEqual(
            found["test"]["skipped"], "no code changed since main"
        )
        self.assertTrue(found["branch"]["passed"])
        self.assertNotIn("skipped", found["docs"])
        self.assertFalse(any("py-branch" in command for command in self.ran))

    def test_a_changed_source_file_runs_every_gate(self):
        self.changed = f"{COMPOSE}/composecheck/rules.py\n"
        _, found = self._report("--since", "main")
        self.assertNotIn("skipped", found["test"])
        self.assertNotIn("skipped", found["branch"])

    def test_git_that_cannot_say_runs_every_gate(self):
        self.git_code = 128
        _, found = self._report("--since", "main")
        self.assertNotIn("skipped", found["branch"])

    def test_git_that_cannot_run_runs_every_gate(self):
        self._patch(common, "run", self._refuse_git)
        _, found = self._report("--since", "main")
        self.assertNotIn("skipped", found["branch"])

    def test_the_test_gate_is_taken_from_the_branch_gate(self):
        _, found = self._report("--tests-once")
        self.assertEqual(found["test"]["via"], "branch")
        self.assertEqual(found["test"]["tests"], 5)
        self.assertFalse(any("py-test" in command for command in self.ran))

    def test_without_the_option_the_tests_run_twice(self):
        _, found = self._report()
        self.assertNotIn("via", found["test"])
        self.assertTrue(any("py-test" in command for command in self.ran))

    def test_a_failed_branch_gate_fails_the_test_gate_taken_from_it(self):
        self._patch(
            common, "run",
            lambda command, cwd, seconds: common.Done(1, UNCOVERED),
        )
        code, found = self._report("--tests-once")
        self.assertEqual(code, 1)
        self.assertFalse(found["test"]["passed"])
