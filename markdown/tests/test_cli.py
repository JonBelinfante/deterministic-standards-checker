# python-kind: test
"""The command line of the empty checker."""

import io
import json
from pathlib import Path
import tempfile
import unittest

from markdowncheck import catalogue, cli
from markdowncheck.rules import registry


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


class TheRegistry(unittest.TestCase):
    def test_every_rule_in_the_catalogue_is_registered_and_no_other(self):
        listed = sorted(rule.id for rule in catalogue.Catalogue.load().rules)
        built = [rule.rule_id for rule in registry.all_rules()]
        self.assertEqual(built, listed)
