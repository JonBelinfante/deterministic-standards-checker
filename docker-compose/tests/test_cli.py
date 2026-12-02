# python-kind: test
"""The command line end to end (P2-9, P2-10; design section 6).

It covers exit codes 0, 1, 2 and 3, the output formats, and the `rules`,
`explain` and `version` commands. Each test writes into its own
temporary directory.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile
import unittest

from composecheck import cli
from composecheck.catalogue import Catalogue
from composecheck.exits import (
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
)
from composecheck.rules.base import Rule
from composecheck.version import __version__

CLEAN = b"# compose-kind: complete\nservices:\n  web:\n    image: nginx\n"
BOM = b"\xef\xbb\xbf" + CLEAN


class _Defect(Rule):
    rule_id = "CMP-STRUCT-004"

    def check_source(self, source):
        raise RuntimeError("boom")


class _CommandLine(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / ".env").write_bytes(b"WEB_PORT=8080\n")
        self.out = io.StringIO()
        self.err = io.StringIO()

    def tearDown(self):
        self._dir.cleanup()

    def _write(self, name, data):
        (self.root / name).write_bytes(data)
        return name

    def _run_cli(self, *args, **options):
        code = cli.main(list(args), out=self.out, err=self.err, **options)
        return code, self.out.getvalue(), self.err.getvalue()

    def _check_args(self, *files, fmt=None):
        args = ["check", "--root", str(self.root), "--env-file", ".env"]
        if fmt:
            args += ["--format", fmt]
        return args + list(files)


class TheCommandLine(_CommandLine):
    """The runs that give a verdict."""

    def test_a_conforming_file_exits_zero(self):
        self._write("ok.yaml", CLEAN)
        code, out, err = self._run_cli(*self._check_args("ok.yaml"))
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertIn(
            "ok.yaml: conforms to the Compose standard, version 1", out
        )
        self.assertEqual(err, "")

    def test_a_file_that_breaks_a_rule_exits_one_with_the_rule_named(self):
        self._write("bad.yaml", BOM)
        code, out, _ = self._run_cli(*self._check_args("bad.yaml"))
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertIn("bad.yaml:1:1  CMP-STRUCT-004  (P4)", out)
        self.assertIn("Found: the file starts with a byte-order mark", out)

    def test_json_output_names_the_same_finding(self):
        self._write("bad.yaml", BOM)
        code, out, _ = self._run_cli(*self._check_args("bad.yaml", fmt="json"))
        data = json.loads(out)
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertEqual(data["result"], "does-not-conform")
        self.assertEqual(
            data["files"][0]["findings"][0]["rule"], "CMP-STRUCT-004"
        )
        self.assertEqual(data["header"]["envFiles"], [".env"])

    def test_a_missing_file_exits_two_with_no_report(self):
        code, out, err = self._run_cli(*self._check_args("missing.yaml"))
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertEqual(out, "")
        self.assertIn("missing.yaml is missing", err)

    def test_a_missing_env_file_exits_two(self):
        self._write("ok.yaml", CLEAN)
        args = [
            "check",
            "--root",
            str(self.root),
            "--env-file",
            "nope.env",
            "ok.yaml"
        ]
        code, _, err = self._run_cli(*args)
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("the env file nope.env is missing", err)


class TheExitCodesAndCommands(_CommandLine):
    """The refusals, and the other commands."""

    def test_a_missing_option_is_a_usage_error_with_exit_two(self):
        code = self._run_cli("check", "--root", str(self.root), "ok.yaml")[0]
        self.assertEqual(code, EXIT_INPUT_ERROR)

    def test_a_rule_that_raises_exits_three_with_no_verdict(self):
        self._write("ok.yaml", CLEAN)
        code, out, err = self._run_cli(
            *self._check_args("ok.yaml"), rule_classes=[_Defect]
        )
        self.assertEqual(code, EXIT_DID_NOT_RUN)
        self.assertEqual(out, "")
        self.assertIn("did not run", err)
        self.assertIn("CMP-STRUCT-004", err)

    def test_rules_lists_every_rule_of_the_standard(self):
        code, out, _ = self._run_cli("rules")
        self.assertEqual(code, EXIT_CONFORMS)
        listed = [line.split("  ")[0] for line in out.splitlines()]
        self.assertEqual(len(listed), len(Catalogue.load().rules))
        self.assertTrue(all(line.startswith("CMP-") for line in listed))

    def test_explain_shows_the_text_reason_fix_and_principles(self):
        code, out, _ = self._run_cli("explain", "STRUCT-005")
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertIn("CMP-STRUCT-005", out)
        self.assertIn("Why: ", out)
        self.assertIn("Fix: ", out)
        self.assertIn("Principles: P2 Explicit over implicit", out)

    def test_explain_an_unknown_rule_is_a_usage_error(self):
        code, _, err = self._run_cli("explain", "STRUCT-999")
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("there is no rule", err)

    def test_version_prints_the_checker_version(self):
        code, out, _ = self._run_cli("version")
        self.assertEqual(code, EXIT_CONFORMS)
        self.assertEqual(out, f"composecheck {__version__}\n")
