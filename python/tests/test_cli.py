# python-kind: test
"""The command line, end to end (C-9)."""

import contextlib
import io
import itertools
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from typing import override
import unittest
from unittest import mock

from pythoncheck import catalogue, cli, version
from pythoncheck.rules import base, registry

PYTHON_FOLDER = Path(__file__).resolve().parent.parent
RULES = [
    {"id": f"PYT-FAKE-00{number}", "family": "FAKE", "stage": 3,
     "principles": ["P1"], "text": f"Rule text {number}.",
     "why": f"Why {number}.", "fix": f"Fix {number}.",
     "profiles": ["S", "L", "T"]}
    for number in (1, 2)
]
DATA = catalogue.Catalogue({
    "standard": {"name": "Python standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "Fail predictably"}],
    "rules": RULES,
})


class _Quiet(base.Rule):
    rule_id = "PYT-FAKE-001"

    @override
    def check_source(self, source):
        return base.Outcome(True)


class _NoisyAtLineTwo(base.Rule):
    rule_id = "PYT-FAKE-002"

    @override
    def check_source(self, source):
        return base.Outcome(True, (base.Finding(2, 1, "a fake finding"),))


class _Raises(base.Rule):
    rule_id = "PYT-FAKE-002"

    @override
    def check_source(self, source):
        raise KeyError("password=hunter2")


class WithFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "a.py").write_text("x = 1\ny = 2\n", encoding="utf-8")

    def run_cli(self, *argv, rules=(), clock=None):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(list(argv), data=DATA, rules=list(rules), clock=clock,
                        out=out, err=err)
        return code, out.getvalue(), err.getvalue()


class TheCheck(WithFolder):
    """Tests of the check."""

    def test_a_file_that_conforms_is_exit_0(self):
        code, out, err = self.run_cli("check", "--root", str(self.root),
                                      "a.py", rules=[_Quiet()])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("a.py: conforms to the Python standard, version 1", out)

    def test_a_file_that_does_not_conform_is_exit_1(self):
        code, out, _ = self.run_cli("check", "--root", str(self.root), "a.py",
                                    rules=[_Quiet(), _NoisyAtLineTwo()])
        self.assertEqual(code, 1)
        self.assertIn("a.py:2:1  PYT-FAKE-002  (P1)", out)
        self.assertIn("  Found: a fake finding", out)
        self.assertIn("a.py: does not conform to the Python standard", out)

    def test_the_format_json(self):
        code, out, _ = self.run_cli("check", "--root", str(self.root),
                                    "--format", "json", "a.py",
                                    rules=[_Quiet(), _NoisyAtLineTwo()])
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(data["result"], "does-not-conform")
        self.assertEqual(data["header"]["rulesChecked"], 2)
        self.assertEqual(data["header"]["inputs"], ["a.py"])

    def test_several_files_are_reported_in_path_order(self):
        (self.root / "b.py").write_text("x = 1\n", encoding="utf-8")
        out = self.run_cli("check", "--root", str(self.root), "b.py",
                           "a.py", rules=[_Quiet()])[1]
        self.assertLess(out.index("a.py:"), out.index("b.py:"))

    def test_the_same_run_gives_the_same_bytes(self):
        arguments = ("check", "--root", str(self.root), "a.py")
        first = self.run_cli(*arguments, rules=[_NoisyAtLineTwo()])
        second = self.run_cli(*arguments, rules=[_NoisyAtLineTwo()])
        self.assertEqual(first, second)


class TheInputErrors(WithFolder):
    """Tests of the input errors."""

    def test_a_missing_file_is_exit_2(self):
        code, out, err = self.run_cli("check", "--root", str(self.root),
                                      "nope.py")
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err, "pythoncheck: nope.py is missing or is not a "
                              "file\n")

    def test_a_file_outside_the_root_is_exit_2(self):
        code, _, err = self.run_cli("check", "--root", str(self.root),
                                    "../x.py")
        self.assertEqual(code, 2)
        self.assertIn("is outside the root", err)

    def test_a_root_that_is_not_a_folder_is_exit_2(self):
        code, _, err = self.run_cli("check", "--root",
                                    str(self.root / "a.py"), "a.py")
        self.assertEqual(code, 2)
        self.assertIn("is not a directory", err)

    def test_a_usage_error_is_exit_2(self):
        for argv in ([], ["check"], ["check", "--root", "."],
                     ["check", "a.py"], ["nonsense"],
                     ["check", "--root", ".", "--format", "xml", "a.py"],
                     ["check", "--root", ".", "--config", "x", "a.py"]):
            with self.subTest(argv=argv), mock.patch(
                "sys.stderr", io.StringIO()
            ):
                self.assertEqual(self.run_cli(*argv)[0], 2)

    def test_help_is_exit_0(self):
        with mock.patch("sys.stdout", io.StringIO()):
            self.assertEqual(self.run_cli("--help")[0], 0)

    def test_no_option_names_a_rule_or_a_limit(self):
        text = cli.make_parser().format_help()
        for word in ("--rule", "--disable", "--enable", "--limit",
                     "--config", "--select", "--ignore"):
            self.assertNotIn(word, text)


class TheFaults(WithFolder):
    """Tests of the faults."""

    def test_a_rule_that_raises_is_exit_3_and_hides_the_value(self):
        code, out, err = self.run_cli("check", "--root", str(self.root),
                                      "a.py", rules=[_Quiet(), _Raises()])
        self.assertEqual((code, out), (3, ""))
        self.assertEqual(
            err, "pythoncheck: did not run: rule PYT-FAKE-002 failed on "
                 "a.py (KeyError)\n")
        self.assertNotIn("hunter2", err)

    def test_the_time_limit_is_exit_3(self):
        ticks = itertools.chain([0, 0, 0], itertools.repeat(6_000_000_000))
        code, out, err = self.run_cli(
            "check", "--root", str(self.root), "a.py", rules=[_Quiet()],
            clock=lambda: next(ticks))
        self.assertEqual((code, out), (3, ""))
        self.assertIn("did not run: the time limit of 5 seconds", err)

    def test_a_file_that_takes_too_long_to_parse_is_exit_3(self):
        ticks = itertools.chain([0], itertools.repeat(6_000_000_000))
        code, out, err = self.run_cli(
            "check", "--root", str(self.root), "a.py", rules=[_Quiet()],
            clock=lambda: next(ticks))
        self.assertEqual((code, out), (3, ""))
        self.assertEqual(
            err, "pythoncheck: did not run: the time limit of 5 seconds "
                 "was reached at a.py\n")

    def test_a_rule_missing_from_the_catalogue_is_exit_3(self):
        class Unknown(base.Rule):
            rule_id = "PYT-FAKE-099"

            @override
            def check_source(self, source):
                return base.Outcome()

        code, _, err = self.run_cli("check", "--root", str(self.root),
                                    "a.py", rules=[Unknown()])
        self.assertEqual(code, 3)
        self.assertIn("not in the catalogue", err)

    def test_a_catalogue_that_is_not_valid_is_exit_3(self):
        with mock.patch.object(catalogue.Catalogue, "load",
                               side_effect=catalogue.CatalogueError("x")):
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(["version"], out=out, err=err)
        self.assertEqual(code, 3)
        self.assertEqual(err.getvalue(),
                         "pythoncheck: did not run: CatalogueError\n")

    def test_a_registry_with_a_repeated_rule_is_exit_3(self):
        with mock.patch.object(registry, "all_rules",
                               side_effect=ValueError("twice")):
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(["rules"], data=DATA, out=out, err=err)
        self.assertEqual((code, out.getvalue()), (3, ""))


class TheOtherCommands(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(list(argv), data=DATA, rules=[], out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def test_version(self):
        self.assertEqual(self.run_cli("version"),
                         (0, f"pythoncheck {version.__version__}\n", ""))

    def test_rules_lists_each_rule_in_order(self):
        self.assertEqual(
            self.run_cli("rules"),
            (0, "PYT-FAKE-001  Rule text 1.\nPYT-FAKE-002  Rule text 2.\n",
             ""))

    def test_explain_by_short_or_full_id(self):
        expected = (
            "PYT-FAKE-001\nRule: Rule text 1.\nWhy: Why 1.\nFix: Fix 1.\n"
            "Principles: P1 Fail predictably\n"
        )
        self.assertEqual(self.run_cli("explain", "FAKE-001"),
                         (0, expected, ""))
        self.assertEqual(self.run_cli("explain", "PYT-FAKE-001")[1], expected)

    def test_explain_an_unknown_rule_is_exit_2(self):
        code, out, err = self.run_cli("explain", "FAKE-009")
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err, "pythoncheck: there is no rule FAKE-009\n")


class TheRealChecker(WithFolder):
    """Tests of the real checker."""

    def _run_module(self, *arguments: str) -> subprocess.CompletedProcess:
        env = {"PATH": os.environ.get("PATH", ""),
               "PYTHONPATH": str(PYTHON_FOLDER)}
        return subprocess.run(
            [sys.executable, "-B", "-m", "pythoncheck", *arguments],
            capture_output=True, text=True, env=env, cwd=str(self.root),
            check=False, timeout=120)

    def test_the_version_through_a_process(self):
        done = self._run_module("version")
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, f"pythoncheck {version.__version__}\n")

    def test_a_check_through_a_process(self):
        text = "# python-kind: test\nVALUE = 1\n"
        (self.root / "test_a.py").write_text(text, encoding="utf-8")
        done = self._run_module("check", "--root", ".", "test_a.py")
        self.assertEqual(done.returncode, 0)
        self.assertIn("test_a.py: conforms to the Python standard, version 1",
                      done.stdout)

    def test_a_usage_error_through_a_process(self):
        done = self._run_module("check")
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage:", done.stderr)

    def test_the_module_runs_as_a_script(self):
        with contextlib.ExitStack() as stack:
            stack.enter_context(
                mock.patch("sys.argv", ["pythoncheck", "version"]))
            out = stack.enter_context(
                mock.patch("sys.stdout", io.StringIO()))
            caught = stack.enter_context(self.assertRaises(SystemExit))
            runpy.run_module("pythoncheck", run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
        self.assertIn("pythoncheck", out.getvalue())
