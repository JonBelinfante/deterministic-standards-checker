# python-kind: test
"""Tests of golden_one, against a fake checker."""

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

from tools.agent_tools import common, golden_one
from tools.agent_tools.tests import fixtures

RULE = "PYT-DOC-001"
FOLDER = f"python/testdata/golden/{RULE}"
GOOD = "pass/good.py"
BAD = "fail/bad.py"


def _report(findings: dict[str, list[tuple[str, int, int]]]) -> str:
    files = [
        {"path": path, "findings": [
            {"rule": rule, "location": {"line": line, "column": column}}
            for rule, line, column in found
        ]}
        for path, found in findings.items()
    ]
    return json.dumps({"files": files})


def _repository(case: unittest.TestCase) -> fixtures.Repository:
    repo = fixtures.Repository(case, golden_one)
    rules = [{"id": RULE}]
    repo.write("python/pythoncheck/data/rules.json",
               json.dumps({"rules": rules}))
    repo.write(f"{FOLDER}/{GOOD}", "")
    repo.write(f"{FOLDER}/pass/good.expected", "")
    repo.write(f"{FOLDER}/{BAD}", "")
    repo.write(f"{FOLDER}/fail/bad.expected", "2:1 5:3")
    return repo


class AnotherCheckout(unittest.TestCase):
    def test_root_is_where_the_checker_runs(self):
        repo = _repository(self)
        with tempfile.TemporaryDirectory() as folder:
            tree = Path(folder).resolve() / "worktree"
            shutil.copytree(repo.root / "python", tree / "python")
            output = _report({GOOD: [], BAD: [(RULE, 2, 1), (RULE, 5, 3)]})
            with mock.patch.object(
                common, "run", return_value=common.Done(1, output)
            ) as run:
                code = repo.call("python", RULE, "--root", str(tree))[0]
        self.assertEqual(code, 0)
        self.assertEqual(run.call_args[0][1], tree / "python")


class Positions(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        patcher = mock.patch.object(common, "run")
        self.run_checker = patcher.start()
        self.addCleanup(patcher.stop)

    def _with(self, *found):
        output = _report({GOOD: [], BAD: list(found)})
        self.run_checker.return_value = common.Done(1, output)
        return self.repo.call("python", RULE)

    def test_the_recorded_positions_pass(self):
        code, report, _ = self._with((RULE, 2, 1), (RULE, 5, 3))
        self.assertEqual(code, 0)
        self.assertTrue(report["passed"])

    def test_a_missing_finding_is_named(self):
        code, report, _ = self._with((RULE, 2, 1))
        self.assertEqual(code, 1)
        self.assertEqual(report["samples"][1], {
            "sample": BAD, "passed": False,
            "missing": ["5:3"], "unexpected": [],
        })

    def test_a_finding_in_the_wrong_place_is_both(self):
        report = self._with((RULE, 2, 1), (RULE, 5, 9))[1]
        self.assertEqual(report["samples"][1]["missing"], ["5:3"])
        self.assertEqual(report["samples"][1]["unexpected"], ["5:9"])

    def test_the_order_of_findings_matters(self):
        code = self._with((RULE, 5, 3), (RULE, 2, 1))[0]
        self.assertEqual(code, 1)

    def test_other_rules_are_ignored(self):
        other = ("PYT-HDR-002", 1, 1)
        code = self._with(other, (RULE, 2, 1), (RULE, 5, 3))[0]
        self.assertEqual(code, 0)

    def test_a_sample_with_no_expected_file_fails(self):
        (self.repo.root / FOLDER / "fail" / "bad.expected").unlink()
        report = self._with((RULE, 2, 1))[1]
        self.assertEqual(report["samples"][1]["problem"], "no .expected file")

    def test_a_checker_with_no_verdict_cannot_answer(self):
        self.run_checker.return_value = common.Done(3, "a rule raised")
        code, report, err = self.repo.call("python", RULE)
        self.assertEqual((code, report), (3, None))
        self.assertIn("a rule raised", err)


    def test_a_report_that_is_not_json_cannot_answer(self):
        self.run_checker.return_value = common.Done(1, "Traceback: broken")
        code, report, err = self.repo.call("python", RULE)
        self.assertEqual((code, report), (3, None))
        self.assertIn("no report (exit 1): Traceback: broken", err)


class JudgedPaths(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)
        self.repo.write(f"{FOLDER}/paths.json",
                        json.dumps({"good": "a/b/good.py"}))
        self.seen = []
        patcher = mock.patch.object(common, "run", self._checker)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _checker(self, command, cwd, seconds):
        root = Path(command[command.index("--root") + 1])
        sample = Path(command[-1])
        self.seen.append((root, sample, sample.is_file()))
        if sample.name == "good.py":
            return common.Done(0, _report({"a/b/good.py": []}))
        found = [(RULE, 2, 1), (RULE, 5, 3)]
        return common.Done(1, _report({"fail/bad.py": found}))

    def test_a_listed_sample_is_judged_under_its_path_alone(self):
        code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 0)
        self.assertEqual(
            [item["sample"] for item in report["samples"]], [GOOD, BAD]
        )
        plain, listed = self.seen
        self.assertEqual(plain[0], self.repo.root / FOLDER)
        root, sample, existed = listed
        self.assertEqual(sample, root / "a/b/good.py")
        self.assertTrue(existed)
        self.assertNotEqual(root, self.repo.root / FOLDER)

    def test_a_listed_sample_the_checker_does_not_report_has_no_findings(self):
        self.repo.write(f"{FOLDER}/pass/good.expected", "1:1")
        with mock.patch.object(
            common, "run", return_value=common.Done(0, _report({}))
        ):
            code, report, _ = self.repo.call("python", RULE)
        self.assertEqual(code, 1)
        self.assertEqual(report["samples"][0]["missing"], ["1:1"])


class WithoutPositions(unittest.TestCase):
    def setUp(self):
        self.repo = fixtures.Repository(self, golden_one)
        folder = "docker-compose/testdata/golden/CMP-ENV-001"
        self.repo.write(
            "docker-compose/composecheck/data/rules.json",
            json.dumps({"rules": [{"id": "CMP-ENV-001"}]}),
        )
        self.repo.write(f"{folder}/pass/good.yaml", "")
        self.env = self.repo.write(f"{folder}/pass/good.env", "")
        self.repo.write(f"{folder}/fail/bad.yaml", "")
        self.commands = []
        patcher = mock.patch.object(common, "run", self._checker)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _checker(self, command, cwd, seconds):
        self.commands.append(command)
        found = {"pass/good.yaml": []}
        if command[-1].endswith("fail/bad.yaml"):
            found = {"fail/bad.yaml": [("CMP-ENV-001", 1, 1)]}
        return common.Done(0, _report(found))

    def test_fires_or_not_is_what_counts(self):
        code, report, _ = self.repo.call("docker-compose", "CMP-ENV-001")
        self.assertEqual(code, 0)
        self.assertEqual(
            [item["fired"] for item in report["samples"]], [False, True]
        )

    def test_a_sample_with_an_env_file_runs_alone_with_it(self):
        self.repo.call("docker-compose", "CMP-ENV-001")
        self.assertEqual(len(self.commands), 2)
        self.assertNotIn("--env-file", self.commands[0])
        self.assertEqual(
            self.commands[1][-3:],
            ["--env-file", str(self.env), str(self.env.with_suffix(".yaml"))],
        )

    def test_only_samples_with_env_files(self):
        folder = self.env.parent.parent
        (folder / "fail" / "bad.yaml").unlink()
        self.repo.call("docker-compose", "CMP-ENV-001")
        self.assertEqual(len(self.commands), 1)


class Refusals(unittest.TestCase):
    def setUp(self):
        self.repo = _repository(self)

    def test_a_rule_with_no_samples(self):
        code, _, err = self.repo.call("python", "PYT-DOC-009")
        self.assertEqual(code, 2)
        self.assertIn("no golden samples", err)

    def test_a_rule_that_is_not_in_the_catalogue(self):
        self.repo.write("python/testdata/golden/PYT-DOC-002/fail/x.py", "")
        code, _, err = self.repo.call("python", "PYT-DOC-002")
        self.assertEqual(code, 2)
        self.assertIn("not in the flavour's rules.json", err)

    def test_a_rule_limited_to_some_script_sizes(self):
        rule = {"id": "BSH-LOG-001", "tiers": "large"}
        self.repo.write("bash/bashcheck/data/rules.json",
                        json.dumps({"rules": [rule]}))
        self.repo.write("bash/testdata/golden/BSH-LOG-001/fail/x.sh", "")
        code, _, err = self.repo.call("bash", "BSH-LOG-001")
        self.assertEqual(code, 3)
        self.assertIn("script sizes", err)


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["golden_one", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(golden_one.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
