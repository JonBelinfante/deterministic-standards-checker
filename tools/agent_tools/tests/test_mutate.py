# python-kind: test
"""Tests of mutate, end to end on a very small checker."""

from __future__ import annotations

import contextlib
import dataclasses
import io
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, mutate
from tools.agent_tools.tests import fixtures

RULE = "PYT-LAY-001"
FOLDER = f"python/testdata/golden/{RULE}"
MODULE = "python/pythoncheck/rules/width.py"
RULE_TEXT = """class Width:
    rule_id = "PYT-LAY-001"

    def fires(self, line):
        if len(line) > 5:
            return True
        return False
"""
CLI_TEXT = """import json
import pathlib
import sys

from pythoncheck.rules import width


def main(argv, out=None, err=None):
    root = pathlib.Path(argv[2])
    paths = [pathlib.Path(a) for a in argv if a.endswith(".py")]
    files = []
    for path in paths:
        lines = path.read_text().splitlines()
        found = [
            {"rule": width.Width.rule_id,
             "location": {"line": n, "column": 1}}
            for n, line in enumerate(lines, 1) if width.Width().fires(line)
        ]
        files.append(
            {"path": path.relative_to(root).as_posix(), "findings": found}
        )
    (out or sys.stdout).write(json.dumps({"files": files}))
    return 0
"""
MAIN_TEXT = (
    "import sys\n\nfrom pythoncheck import cli\n\ncli.main(sys.argv[1:])\n"
)


def _sample(repo, kind, name, text, expected):
    repo.write(f"{FOLDER}/{kind}/{name}.py", text)
    repo.write(f"{FOLDER}/{kind}/{name}.expected", expected)


def _repository(case: unittest.TestCase) -> fixtures.Repository:
    repo = fixtures.Repository(case, mutate)
    package = "python/pythoncheck"
    repo.write(f"{package}/__init__.py", "")
    repo.write(f"{package}/__main__.py", MAIN_TEXT)
    repo.write(f"{package}/cli.py", CLI_TEXT)
    repo.write(f"{package}/rules/__init__.py", "")
    repo.write(f"{package}/rules/registry.py", "\nFAMILIES = ()\n")
    repo.write(MODULE, RULE_TEXT)
    repo.write(f"{package}/data/rules.json",
               '{"rules": [{"id": "PYT-LAY-001"}]}')
    _sample(repo, "fail", "six", "123456\n", "1:1")
    flavours = common.load_flavours()
    here = dataclasses.replace(flavours["python"], interpreter=sys.executable)
    patcher = mock.patch.object(
        common, "load_flavours", return_value={**flavours, "python": here}
    )
    patcher.start()
    case.addCleanup(patcher.stop)
    return repo


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def test_samples_on_both_sides_of_the_limit_catch_every_break(self):
        _sample(self.repo, "pass", "five", "12345\n", "")
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 0, report)
        rule = report["rules"][0]
        self.assertEqual(rule["survivors"], [])
        self.assertGreater(rule["breaks"], 0)

    def test_no_sample_at_the_limit_lets_the_boundary_break_survive(self):
        _sample(self.repo, "pass", "two", "12\n", "")
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 1)
        rule = report["rules"][0]
        self.assertIn(
            {"line": 5, "before": "len(line) > 5",
             "after": "(len(line) >= 5)"},
            rule["survivors"],
        )
        self.assertEqual(rule["branches_not_reached"], [])

    def test_a_path_no_sample_takes_is_named(self):
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 1)
        rule = report["rules"][0]
        self.assertEqual(rule["lines_not_reached"], [7])
        self.assertEqual(rule["branches_not_reached"], ["5 -> 7"])

    def test_root_examines_another_checkout(self):
        _sample(self.repo, "pass", "five", "12345\n", "")
        with tempfile.TemporaryDirectory() as folder:
            tree = Path(folder) / "worktree"
            shutil.copytree(self.repo.root / "python", tree / "python")
            (tree / FOLDER / "pass/five.py").write_text(
                "12\n", encoding="utf-8"
            )
            code, report, _ = self.repo.call(
                "python", RULE, "--root", str(tree)
            )
        self.assertEqual(code, 1)
        self.assertTrue(report["rules"][0]["survivors"])

    def test_a_sample_judged_under_its_own_path_still_counts(self):
        _sample(self.repo, "pass", "five", "12345\n", "")
        self.repo.write(f"{FOLDER}/paths.json", '{"five": "a/b/five.py"}')
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["rules"][0]["lines_not_reached"], [])

    def test_every_sample_judged_under_its_own_path(self):
        _sample(self.repo, "pass", "five", "12345\n", "")
        self.repo.write(
            f"{FOLDER}/paths.json",
            '{"five": "a/five.py", "six": "b/six.py"}',
        )
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 0, report)

    def test_the_rule_in_the_repository_is_not_changed(self):
        self.repo.call("python", RULE)
        text = (self.repo.root / MODULE).read_text(encoding="utf-8")
        self.assertEqual(text, RULE_TEXT)


class TheRefusals(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def test_a_flavour_it_does_not_support(self):
        code, _, err = self.repo.call("bash", "BSH-PRS-001")
        self.assertEqual(code, 2)
        self.assertIn("registry lists family modules", err)

    def test_a_rule_with_no_module(self):
        code, _, err = self.repo.call("python", "PYT-LAY-999")
        self.assertEqual(code, 2)
        self.assertIn("found 0", err)

    def test_samples_that_fail_before_anything_is_broken(self):
        _sample(self.repo, "pass", "wrong", "1234567\n", "")
        code, _, err = self.repo.call("python", RULE)
        self.assertEqual(code, 3)
        self.assertIn("do not pass before anything is broken", err)

    def test_a_checker_that_gives_no_verdict(self):
        self.repo.write(
            "python/pythoncheck/__main__.py", "raise SystemExit(3)"
        )
        code, _, err = self.repo.call("python", RULE)
        self.assertEqual(code, 3)
        self.assertIn("do not pass before anything is broken", err)

    def test_breaks_that_cannot_be_listed(self):
        real = common.run

        def fake(command, cwd, seconds):
            if "tools.agent_tools.mutants" in command:
                return common.Done(2, "no parse")
            return real(command, cwd, seconds)

        with mock.patch.object(common, "run", fake):
            code, _, err = self.repo.call("python", RULE)
        self.assertEqual(code, 3)
        self.assertIn("could not list the breaks: no parse", err)

    def test_covtrace_giving_no_report(self):
        real = common.run

        def fake(command, cwd, seconds):
            if "covtrace" in command:
                return common.Done(1, "boom")
            return real(command, cwd, seconds)

        with mock.patch.object(common, "run", fake):
            code, _, err = self.repo.call("python", RULE)
        self.assertEqual(code, 3)
        self.assertIn("covtrace gave no report: boom", err)

    def test_a_break_that_makes_the_checker_loop_is_caught_and_listed(self):
        real = common.run
        calls = []

        def fake(command, cwd, seconds):
            if "covtrace" not in command and "pythoncheck" in command:
                calls.append(seconds)
                if len(calls) > 1:
                    message = f"timed out after {seconds} seconds: python"
                    raise common.CannotRunError(message)
            return real(command, cwd, seconds)

        with mock.patch.object(common, "run", fake):
            code, out, _ = self.repo.call("python", RULE)
        report = out["rules"][0]
        self.assertIn(code, (0, 1))
        self.assertEqual(report["survivors"], [])
        self.assertEqual(len(report["timeouts"]), report["breaks"])
        self.assertEqual(set(calls[1:]), {mutate.LEAST})

    def test_rules_examined_at_once_give_the_report_of_one_at_a_time(self):
        first = self.repo.call("python", RULE, RULE)
        second = self.repo.call("python", RULE, RULE, "--jobs", "2")
        self.assertEqual(first, second)
        self.assertEqual(len(first[1]["rules"]), 2)

    def test_a_progress_event_is_written_every_few_mutants(self):
        with (
            mock.patch.object(mutate, "EVERY", 1),
            mock.patch.object(mutate.events, "log") as log,
        ):
            self.repo.call("python", RULE)
        written = [call.args[2] for call in log.call_args_list]
        self.assertIn(mutate.events.PROGRESS, written)

    def test_the_limit_is_ten_times_the_plain_run_and_at_least_ten_s(self):
        self.assertEqual(mutate._limit(0.2), 10)
        self.assertEqual(mutate._limit(3.0), 31)


class AsAProgram(unittest.TestCase):
    def test_it_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["mutate", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(mutate.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
