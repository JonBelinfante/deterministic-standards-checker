# python-kind: test
"""The command line of the empty checker."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from markdowncheck import catalogue, cli, deadline, exits, sources, version
from markdowncheck.rules import registry


def _entry(number: int) -> dict[str, object]:
    return {
        "id": f"MKD-FAKE-{number:03d}", "family": "FAKE", "stage": 3,
        "principles": ["P2", "P1"], "text": f"Text {number}.",
        "why": f"Why {number}.", "fix": f"Fix {number}.",
    }


DATA = catalogue.Catalogue({
    "standard": {"name": "Markdown standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "One"}, {"id": "P2", "name": "Two"}],
    "rules": [_entry(2), _entry(1)],
})


def _streams(*argv: str) -> tuple[int, str, str]:
    out = io.StringIO()
    err = io.StringIO()
    code = cli.main(list(argv), data=DATA, rules=(), out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def _run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    code = cli.main(list(argv), out=out, err=io.StringIO())
    return code, out.getvalue()


class TheCommandLine(unittest.TestCase):
    def test_a_file_is_checked_and_the_verdict_is_json(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "one.md").write_bytes(b"")
            code, text = _run(
                "check", "--root", folder, "--format", "json", "one.md"
            )
        self.assertIn(code, (0, 1))
        self.assertIsInstance(json.loads(text), dict)

    def test_a_file_in_the_verdict_has_no_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "one.md").write_bytes(b"")
            _, text = _run(
                "check", "--root", folder, "--format", "json", "one.md"
            )
        self.assertEqual(
            list(json.loads(text)["files"][0]),
            ["path", "result", "rulesApplied", "rulesNotApplicable",
             "findings"],
        )

    def test_a_missing_file_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            code, _ = _run("check", "--root", folder, "no.md")
        self.assertEqual(code, 2)


class TheCommandsThatCheckNoFile(unittest.TestCase):
    def test_version_prints_the_name_and_the_version(self):
        self.assertEqual(
            _streams("version"),
            (0, f"markdowncheck {version.__version__}\n", ""),
        )

    def test_rules_lists_the_catalogue_in_order_of_identifier(self):
        self.assertEqual(
            _streams("rules"),
            (0, "MKD-FAKE-001  Text 1.\nMKD-FAKE-002  Text 2.\n", ""),
        )

    def test_explain_gives_the_text_reason_fix_and_principles(self):
        expected = (
            "MKD-FAKE-001\nRule: Text 1.\nWhy: Why 1.\nFix: Fix 1.\n"
            "Principles: P2 Two; P1 One\n"
        )
        for rule_id in ("MKD-FAKE-001", "FAKE-001"):
            with self.subTest(rule=rule_id):
                self.assertEqual(
                    _streams("explain", rule_id), (0, expected, "")
                )

    def test_explain_of_an_unknown_rule_is_an_input_error(self):
        self.assertEqual(
            _streams("explain", "FAKE-999"),
            (2, "", "markdowncheck: there is no rule FAKE-999\n"),
        )


class TheRoot(unittest.TestCase):
    def test_a_root_that_is_not_there_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            root = str(Path(folder) / "absent")
            self.assertEqual(
                _streams("check", "--root", root, "one.md"),
                (2, "",
                 f"markdowncheck: --root {root} is not a directory\n"),
            )

    def test_a_root_that_is_a_file_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "one.md"
            path.write_bytes(b"")
            code, out, err = _streams("check", "--root", str(path), "one.md")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("is not a directory", err)


class TheArguments(unittest.TestCase):
    def _parse(self, *argv: str) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = _streams(*argv)[0]
        return code, out.getvalue(), err.getvalue()

    def test_no_command_is_an_input_error(self):
        code, out, err = self._parse()
        self.assertEqual((code, out), (2, ""))
        self.assertIn("usage:", err)

    def test_a_check_with_no_file_is_an_input_error(self):
        code, out, err = self._parse("check", "--root", "folder")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("usage:", err)

    def test_help_is_exit_0(self):
        code, out, err = self._parse("--help")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("usage:", out)

    def test_an_exit_with_no_number_is_an_input_error(self):
        for request in (SystemExit(), SystemExit("a message")):
            with (
                self.subTest(code=request.code),
                mock.patch.object(cli, "make_parser", side_effect=request),
            ):
                self.assertEqual(_streams("version"), (2, "", ""))


class WhatStoppedTheRun(unittest.TestCase):
    def _fault(self, error: Exception) -> tuple[int, str]:
        err = io.StringIO()
        return cli.fault_exit(error, err), err.getvalue()

    def test_an_input_error_is_exit_2_with_its_words(self):
        self.assertEqual(
            self._fault(sources.InputError("no such file")),
            (2, "markdowncheck: no such file\n"),
        )

    def test_a_run_that_did_not_happen_is_exit_3_with_its_reason(self):
        self.assertEqual(
            self._fault(exits.DidNotRunError("a reason")),
            (3, "markdowncheck: did not run: a reason\n"),
        )

    def test_a_time_limit_is_exit_3_with_its_words(self):
        self.assertEqual(
            self._fault(deadline.TimeLimitError("too slow at a.md")),
            (3, "markdowncheck: did not run: too slow at a.md\n"),
        )

    def test_another_fault_is_exit_3_with_its_kind_only(self):
        for error in (
            catalogue.CatalogueError("planted-words"),
            ValueError("planted-words"),
        ):
            kind = type(error).__name__
            with self.subTest(kind=kind):
                self.assertEqual(
                    self._fault(error),
                    (3, f"markdowncheck: did not run: {kind}\n"),
                )


class TheRegistry(unittest.TestCase):
    def test_every_rule_in_the_catalogue_is_registered_and_no_other(self):
        listed = sorted(rule.id for rule in catalogue.Catalogue.load().rules)
        built = [rule.rule_id for rule in registry.all_rules()]
        self.assertEqual(built, listed)
