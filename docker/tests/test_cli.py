# python-kind: test
"""The command line end to end (P2-9; design section 6).

Exit codes 0, 1, 2 and 3, the output formats, and the `rules`, `explain`
and `version` commands. Each test writes into its own temporary
directory.
"""
import io
from itertools import chain
import json
from pathlib import Path
import runpy
import sys
import tempfile
from unittest import mock
import unittest

from dockerfilecheck import cli
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.exits import (
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
)
from dockerfilecheck.rules.base import Finding, Outcome, Rule
from dockerfilecheck.rules.registry import RULES
from dockerfilecheck.version import __version__
from tests.fakes import catalogue, entry

CLEAN = b"FROM python:3.12.4\nUSER app\n"


class Flags(Rule):
    """A rule that reports line 2 of any file."""
    rule_id = "DKF-TEST-001"

    def check_source(self, source):
        """Judge the file against DKF-TEST-001.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, [Finding(2, 1, "the second line is wrong")])


class _Quiet(Rule):
    rule_id = "DKF-TEST-001"

    def check_source(self, source):
        """Judge the file against DKF-TEST-001.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True)


class _Defect(Rule):
    rule_id = "DKF-TEST-001"

    def check_source(self, source):
        """Judge the file against DKF-TEST-001.

        Args:
            source: The file.
        """
        raise RuntimeError("boom")


CATALOGUE = catalogue(
    entry("DKF-TEST-001", principles=("P1", "P2")), entry("DKF-TEST-002")
)


class _CliCase(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        self.out = io.StringIO()
        self.err = io.StringIO()

    def tearDown(self):
        self._dir.cleanup()

    def write(self, name, data=CLEAN):
        (self.root / name).write_bytes(data)
        return name

    def run_cli(self, *args, **options):
        options.setdefault("catalogue", CATALOGUE)
        code = cli.main(list(args), out=self.out, err=self.err, **options)
        return code, self.out.getvalue(), self.err.getvalue()

    def check_args(self, *files, fmt=None):
        args = ["check", "--root", str(self.root)]
        if fmt:
            args += ["--format", fmt]
        return args + list(files)


class TheCommandLine(_CliCase):
    """The verdicts and exit codes of `check`."""

    def test_a_conforming_file_exits_zero(self):
        self.write("ok.Dockerfile")
        code, out, err = self.run_cli(
            *self.check_args("ok.Dockerfile"), rule_classes=[_Quiet]
        )
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertIn(
            "ok.Dockerfile: conforms to the Test standard, version 1", out
        )
        self.assertEqual(err, "")

    def test_a_file_that_breaks_a_rule_exits_one_with_the_rule_named(self):
        self.write("bad.Dockerfile")
        code, out, _ = self.run_cli(
            *self.check_args("bad.Dockerfile"), rule_classes=[Flags]
        )
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertIn("bad.Dockerfile:2:1  DKF-TEST-001  (P1, P2)", out)
        self.assertIn("Found: the second line is wrong", out)
        self.assertIn("Why: Why DKF-TEST-001.", out)
        self.assertIn("Fix: Fix DKF-TEST-001.", out)

    def test_json_output_names_the_same_finding(self):
        self.write("bad.Dockerfile")
        code, out, _ = self.run_cli(
            *self.check_args("bad.Dockerfile", fmt="json"),
            rule_classes=[Flags],
        )
        data = json.loads(out)
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertEqual(data["result"], "does-not-conform")
        self.assertEqual(
            data["files"][0]["findings"][0]["rule"], "DKF-TEST-001"
        )
        self.assertEqual(data["files"][0]["target"], "linux")
        self.assertEqual(data["header"]["inputs"], ["bad.Dockerfile"])

    def test_several_files_are_judged_in_path_order(self):
        self.write("b.Dockerfile")
        self.write("a.Dockerfile")
        out = self.run_cli(
            *self.check_args("b.Dockerfile", "a.Dockerfile"),
            rule_classes=[_Quiet],
        )[1]
        self.assertLess(
            out.index("a.Dockerfile: "), out.index("b.Dockerfile: ")
        )

    def test_a_file_that_does_not_parse_still_gets_a_verdict_from_the_rules(
        self
    ):
        self.write("odd.Dockerfile", b"RUM x\n")
        code = self.run_cli(
            *self.check_args("odd.Dockerfile"), rule_classes=[_Quiet]
        )[0]
        self.assertEqual(code, EXIT_CONFORMS)

    def test_a_missing_file_exits_two_with_no_report(self):
        code, out, err = self.run_cli(
            *self.check_args("missing.Dockerfile"), rule_classes=[_Quiet]
        )
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertEqual(out, "")
        self.assertIn("missing.Dockerfile is missing", err)

    def test_a_root_that_is_not_a_directory_exits_two(self):
        code, _, err = self.run_cli(
            "check", "--root", str(self.root / "nope"), "a.Dockerfile"
        )
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("is not a directory", err)

    def test_a_missing_option_is_a_usage_error_with_exit_two(self):
        code = self.run_cli("check", "ok.Dockerfile")[0]
        self.assertEqual(code, EXIT_INPUT_ERROR)

    def test_help_exits_zero(self):
        code = self.run_cli("--help")[0]
        self.assertEqual(code, 0)

    def test_a_rule_that_raises_exits_three_with_no_verdict(self):
        self.write("ok.Dockerfile")
        code, out, err = self.run_cli(
            *self.check_args("ok.Dockerfile"), rule_classes=[_Defect]
        )
        self.assertEqual(code, EXIT_DID_NOT_RUN)
        self.assertEqual(out, "")
        self.assertIn("did not run", err)
        self.assertIn("DKF-TEST-001", err)

    def test_the_time_limit_exits_three(self):
        self.write("ok.Dockerfile")
        ticks = iter(range(0, 10 ** 12, 6_000_000_000))
        code, out, err = self.run_cli(
            *self.check_args("ok.Dockerfile"),
            rule_classes=[_Quiet],
            clock=lambda: next(ticks),
        )
        self.assertEqual(code, EXIT_DID_NOT_RUN)
        self.assertEqual(out, "")
        self.assertIn("time limit", err)


class TheOtherCommands(_CliCase):
    """The other commands and the defaults."""

    def test_rules_lists_every_rule_of_the_standard(self):
        code, out, _ = self.run_cli("rules")
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertEqual(
            [line.split("  ")[0] for line in out.splitlines()],
            ["DKF-TEST-001", "DKF-TEST-002"],
        )

    def test_explain_shows_the_text_reason_fix_and_principles(self):
        code, out, _ = self.run_cli("explain", "TEST-001")
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertEqual(
            out,
            (
                "DKF-TEST-001\nRule: Text of DKF-TEST-001.\n"
                "Why: Why DKF-TEST-001.\n"
                "Fix: Fix DKF-TEST-001.\n"
                "Principles: P1 Fail predictably; P2 Explicit over implicit\n"
            ),
        )

    def test_explain_an_unknown_rule_is_a_usage_error(self):
        code, _, err = self.run_cli("explain", "TEST-999")
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("there is no rule", err)

    def test_version_prints_the_checker_version(self):
        code, out, _ = self.run_cli("version")
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertEqual(out, f"dockerfilecheck {__version__}\n")

    def test_the_packaged_catalogue_and_registry_are_the_defaults(self):
        self.write("ok.Dockerfile")
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(self.check_args("ok.Dockerfile"), out=out, err=err)
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertIn(
            f"{len(RULES)} of {len(Catalogue.load().rules)} rules checked",
            out.getvalue(),
        )

    def test_no_option_names_a_rule_or_a_limit(self):
        parser = cli.build_parser()
        commands = chain.from_iterable(
            group.choices.values()
            for group in parser._subparsers._group_actions
        )
        actions = chain.from_iterable(item._actions for item in commands)
        options = {action.dest for action in actions}
        self.assertEqual(
            options - {"help"}, {"root", "format", "files", "rule"}
        )


class TheModuleEntryPoint(unittest.TestCase):
    def test_python_dash_m_runs_the_command_line_and_exits_with_its_code(self):
        with mock.patch.object(
            sys, "argv", ["dockerfilecheck", "version"]
        ), mock.patch.object(sys, "stdout", io.StringIO()), self.assertRaises(
            SystemExit
        ) as caught:
            runpy.run_module("dockerfilecheck", run_name="__main__")
        self.assertEqual(caught.exception.code, EXIT_CONFORMS)
