# python-kind: test
"""Tests of gate, against fake child processes."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, gate, roles

ENCODING = "utf-8"
COMPOSE = "docker-compose"
PASSING = "....\nRan 4 tests in 1.234s\n\nOK\n"
FAILING = """noise
======================================================================
FAIL: test_b (tests.test_x.X)
----------------------------------------------------------------------
Traceback (most recent call last):
AssertionError: 1 != 2
======================================================================
ERROR: test_a (tests.test_x.X)
----------------------------------------------------------------------
Traceback (most recent call last):
ValueError: broken
----------------------------------------------------------------------
Ran 4 tests in 9.9s

FAILED (failures=1, errors=1)
make: *** [py-test] Error 1
"""
COVERED = (
    "808 possible branch arcs, 0 not taken: 100.0% branch coverage\n"
    "3320 executable lines, 0 not run: 100.0% line coverage\n"
)
UNCOVERED = (
    "pkg/b.py:9 -> 12\npkg/a.py:3 -> -1\n"
    "808 possible branch arcs, 2 not taken: 99.8% branch coverage\n"
    "3320 executable lines, 1 not run: 99.9% line coverage\n"
)


class Fixture(unittest.TestCase):
    """A fake repository with one flavour and fake child processes."""

    targets = ("py-test", "py-branch", "py-run")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.folder = self.root / COMPOSE
        for name in (
            "tests/test_architecture.py", "tests/test_golden.py",
            "tests/test_clauses.py", "tools/build_zipapp.py",
            "tools/standard_docs.py",
        ):
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding=ENCODING)
        self._write_makefile(self.targets)
        self.commands = []
        self.folders = []
        self.replies = []
        self._patch(gate, "ROOT", self.root)
        self._patch(common, "run", self._fake_run)
        self.which = self._patch(
            gate.shutil, "which", mock.Mock(return_value="/bin/python3")
        )

    def _patch(self, owner, name, value):
        patcher = mock.patch.object(owner, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)
        return value

    def _write_makefile(self, targets):
        text = "".join(f"{target}:\n\ttrue\n" for target in targets)
        (self.folder / "Makefile").write_text(text, encoding=ENCODING)

    def _fake_run(self, command, cwd, seconds):
        self.commands.append(list(command))
        self.folders.append(cwd)
        code, output = self.replies.pop(0)
        return common.Done(code, output)

    def _call(self, *names):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gate.main([COMPOSE, *names])
        text = out.getvalue()
        return code, json.loads(text) if text else None, err.getvalue()

    def _one(self, name, *replies):
        self.replies = list(replies)
        code, report, _ = self._call(name)
        result = report["gates"][0]
        result.pop("seconds", None)
        return code, result


class TheUnittestGates(Fixture):
    """The unittest gates."""

    def test_a_passing_suite(self):
        code, result = self._one("test", (0, PASSING))
        self.assertEqual(code, 0)
        self.assertEqual(result, {
            "gate": "test", "ran": True, "passed": True, "exit_code": 0,
            "tests": 4, "failures": 0, "errors": 0, "first_failures": [],
        })

    def test_a_failing_suite_names_its_failures_in_order(self):
        code, result = self._one("test", (2, FAILING))
        self.assertEqual(code, 1)
        self.assertEqual((result["failures"], result["errors"]), (1, 1))
        self.assertEqual(result["first_failures"], [
            {"test": "ERROR: test_a (tests.test_x.X)",
             "error": "ValueError: broken"},
            {"test": "FAIL: test_b (tests.test_x.X)",
             "error": "AssertionError: 1 != 2"},
        ])

    def test_no_tests_run_is_a_failure(self):
        code, result = self._one("test", (0, "Ran 0 tests in 0.0s\n\nOK\n"))
        self.assertEqual(code, 1)
        self.assertFalse(result["passed"])

    def test_a_crash_shows_its_first_lines_without_the_root(self):
        crash = f"cannot open {self.root}/x.py\nin {self.root}\n"
        _, result = self._one("test", (2, crash))
        self.assertEqual(result["output"], ["cannot open x.py", "in ."])

    def test_architecture_runs_its_one_module(self):
        code, _ = self._one("architecture", (0, PASSING))
        self.assertEqual(code, 0)
        self.assertEqual(self.commands, [
            ["python3", "-B", "-m", "unittest", "tests.test_architecture"],
        ])

    def test_golden_runs_the_golden_and_clause_modules(self):
        code, _ = self._one("golden", (1, FAILING))
        self.assertEqual(code, 1)
        self.assertEqual(
            self.commands[0][-2:], ["tests.test_golden", "tests.test_clauses"]
        )


class TheBranchGate(Fixture):
    """The branch gate."""

    def test_full_coverage(self):
        code, result = self._one("branch", (0, COVERED))
        self.assertEqual(code, 0)
        self.assertEqual((result["arcs"], result["lines"]), (808, 3320))

    def test_missed_arcs_are_listed_sorted(self):
        code, result = self._one("branch", (2, UNCOVERED))
        self.assertEqual(code, 1)
        self.assertEqual(
            result["missed_arcs"], ["pkg/a.py:3 -> -1", "pkg/b.py:9 -> 12"]
        )

    def test_missed_coverage_fails_even_with_exit_zero(self):
        code, _ = self._one("branch", (0, UNCOVERED))
        self.assertEqual(code, 1)

    def test_output_with_no_summary_fails(self):
        code, result = self._one("branch", (0, "something else\n"))
        self.assertEqual(code, 1)
        self.assertEqual(result["output"], ["something else"])


class TheCommandGates(Fixture):
    """The command gates."""

    def test_run_passes(self):
        code, result = self._one("run", (0, "conforms\n"))
        self.assertEqual((code, result["passed"]), (0, True))

    def test_run_fails_with_what_was_printed(self):
        code, result = self._one("run", (2, "a.yaml:3 finding\n"))
        self.assertEqual(code, 1)
        self.assertEqual(result["output"], ["a.yaml:3 finding"])

    def test_docs_only_checks(self):
        code, _ = self._one("docs", (0, ""))
        self.assertEqual(code, 0)
        self.assertEqual(self.commands[0][-2:],
                         ["tools.standard_docs", "--check"])

    def test_docs_out_of_date_fails(self):
        code, _ = self._one("docs", (1, "out of date\n"))
        self.assertEqual(code, 1)


class TheBuildGate(Fixture):
    """The build gate."""

    def setUp(self):
        super().setUp()
        self.contents = []
        self.folders = []

    def _fake_run(self, command, cwd, seconds):
        folder = Path(command[-1])
        self.folders.append(folder)
        content = self.contents.pop(0)
        if content is None:
            return common.Done(1, "build broke\n")
        (folder / "composecheck.pyz").write_bytes(content)
        return common.Done(0, "")

    def _build(self, *contents):
        self.contents = list(contents)
        code, report, _ = self._call("build")
        return code, report["gates"][0]

    def test_two_identical_builds_pass(self):
        code, result = self._build(b"same", b"same")
        self.assertEqual((code, len(result["sha256"])), (0, 1))

    def test_two_different_builds_fail(self):
        code, result = self._build(b"one", b"two")
        self.assertEqual((code, len(result["sha256"])), (1, 2))

    def test_a_build_that_fails_is_a_failure(self):
        code, result = self._build(None)
        self.assertEqual(code, 1)
        self.assertEqual(result["output"], ["build broke"])

    def test_nothing_is_built_inside_the_flavour(self):
        self._build(b"same", b"same")
        for folder in self.folders:
            self.assertNotIn(self.folder, folder.resolve().parents)


class TheComplexityGate(Fixture):
    """The complexity gate."""

    def test_no_function_over_the_limit(self):
        code, _ = self._one("complexity", (0, "0 of 90 functions over 8\n"))
        self.assertEqual(code, 0)

    def test_a_function_of_this_flavour_over_the_limit(self):
        output = (" 11  docker-compose/composecheck/a.py:3  f\n"
                  " 12  bash/bashcheck/b.py:9  g\n"
                  "2 of 90 functions over 8\n")
        code, result = self._one("complexity", (0, output))
        self.assertEqual(code, 1)
        self.assertEqual(result["over_the_limit"],
                         ["11  docker-compose/composecheck/a.py:3  f"])

    def test_another_flavours_function_does_not_count(self):
        output = (" 12  bash/bashcheck/b.py:9  g\n"
                  "1 of 90 functions over 8\n")
        code, _ = self._one("complexity", (0, output))
        self.assertEqual(code, 0)

    def test_no_report_means_it_could_not_run(self):
        code, result = self._one("complexity", (1, "Traceback\n"))
        self.assertEqual(code, 3)
        self.assertFalse(result["ran"])

    def test_a_flavour_with_its_own_target_uses_it(self):
        self._write_makefile(["py-complexity"])
        code, _ = self._one("complexity", (0, ""))
        self.assertEqual(code, 0)
        self.assertEqual(self.commands, [["make", "-s", "py-complexity"]])


class TheChangelogGate(Fixture):
    """The changelog gate."""

    def test_nothing_missing(self):
        code, _ = self._one("changelog", (0, "changelog_check: fine\n"))
        self.assertEqual(code, 0)

    def test_this_flavours_changelog_is_missing(self):
        line = "changelog_check: docker-compose: 1 golden file(s) changed"
        code, result = self._one("changelog", (1, f"{line}\n"))
        self.assertEqual(code, 1)
        self.assertEqual(result["output"], [line])

    def test_another_flavours_changelog_does_not_count(self):
        code, _ = self._one("changelog", (1, "changelog_check: bash: 1\n"))
        self.assertEqual(code, 0)

    def test_no_base_to_compare_with_means_it_could_not_run(self):
        code, result = self._one("changelog", (2, "bad revision\n"))
        self.assertEqual(code, 3)
        self.assertIn("bad revision", result["problem"])


class TheRefusals(Fixture):
    """The refusals."""

    def test_a_gate_the_flavour_does_not_have(self):
        self._write_makefile(["py-test"])
        code, report, err = self._call("branch")
        self.assertEqual((code, report), (2, None))
        self.assertIn("has no branch gate", err)

    def test_a_folder_with_no_makefile(self):
        (self.folder / "Makefile").unlink()
        code = self._call("test")[0]
        self.assertEqual(code, 2)

    def test_a_missing_file_means_the_gate_is_not_there(self):
        (self.folder / "tests" / "test_golden.py").unlink()
        code = self._call("golden")[0]
        self.assertEqual(code, 2)

    def test_every_gate_is_checked_before_any_runs(self):
        self._write_makefile(["py-test"])
        self._call("test", "branch")
        self.assertEqual(self.commands, [])

    def test_an_unknown_gate_lists_the_valid_ones(self):
        code, report, err = self._call("everything")
        self.assertEqual((code, report), (2, None))
        self.assertIn("unknown gate everything", err)
        self.assertIn("Gates for docker-compose:", err)
        self.assertIn("test", err.split("Gates for")[1])

    def test_a_missing_gate_lists_the_valid_ones(self):
        self._write_makefile(["py-test"])
        err = self._call("run")[2]
        self.assertIn("has no run gate", err)
        listed = err.split("Gates for docker-compose:")[1]
        self.assertIn("test", listed)
        self.assertNotIn("branch", listed)

    def test_the_valid_gates_are_what_the_roles_may_ask_for(self):
        valid = set(gate.GATES)
        for role in roles.load().values():
            self.assertLessEqual(set(role.gates), valid)

    def test_a_missing_interpreter_means_it_could_not_run(self):
        self.which.return_value = None
        code, result = self._one("test")
        self.assertEqual(code, 3)
        self.assertIn("command not found", result["problem"])


class AnotherCheckout(Fixture):
    """Gates run in an agent's worktree."""

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tree = Path(folder.name).resolve() / "worktree"
        shutil.copytree(self.root, self.tree)

    def _there(self, *names):
        return self._call(*names, "--root", str(self.tree))

    def test_a_gate_runs_in_the_named_checkout(self):
        self.replies = [(0, PASSING)]
        code = self._there("test")[0]
        self.assertEqual(code, 0)
        self.assertEqual(self.folders, [self.tree / COMPOSE])

    def test_the_changelog_gate_is_refused(self):
        code, _, err = self._there("changelog")
        self.assertEqual(code, 2)
        self.assertIn("changelog gate cannot be run with --root", err)

    def test_the_shared_complexity_gate_is_refused(self):
        code, _, err = self._there("complexity")
        self.assertEqual(code, 2)
        self.assertIn("complexity gate cannot be run with --root", err)

    def test_a_flavours_own_complexity_target_is_allowed(self):
        makefile = self.tree / COMPOSE / "Makefile"
        makefile.write_text("py-complexity:\n\ttrue\n", encoding=ENCODING)
        self.replies = [(0, "")]
        self.assertEqual(self._there("complexity")[0], 0)


class TheReport(Fixture):
    """The report."""

    def test_gates_are_sorted_and_run_once_each(self):
        self.replies = [(0, "ok\n"), (0, PASSING)]
        code, report, _ = self._call("test", "run", "test")
        self.assertEqual(code, 0)
        self.assertEqual([item["gate"] for item in report["gates"]],
                         ["run", "test"])

    def test_could_not_run_outranks_failed(self):
        self.replies = [(2, "bad revision\n"), (2, FAILING)]
        code, report, _ = self._call("test", "changelog")
        self.assertEqual(code, 3)
        self.assertFalse(report["passed"])

    def test_the_duration_is_not_reported(self):
        self.replies = [(2, FAILING)]
        report = self._call("test")[1]
        self.assertNotIn("9.9s", json.dumps(report))


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["gate", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(gate.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)


class TheJobsOption(Fixture):
    """Gates run at once give the report of gates run one at a time."""

    def _report(self, *arguments):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gate.main([COMPOSE, "architecture", "docs", "golden",
                              *arguments])
        return code, out.getvalue()

    def test_the_report_does_not_depend_on_the_number_of_jobs(self):
        self._patch(
            common, "run",
            lambda command, cwd, seconds: common.Done(0, PASSING),
        )
        self.assertEqual(self._report(), self._report("--jobs", "3"))
        self.assertEqual(self._report()[0], 0)
