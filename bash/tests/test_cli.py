# python-kind: test
"""Tests for bashcheck/cli.py.

Tests for bashcheck/cli.py: arguments, output, exit codes (0 conforms, 1
does not, 2 usage or input, 3 internal).
"""
import io
import json
from pathlib import Path
import unittest
from unittest import mock

from bashcheck import cli, describe
from bashcheck.catalogue import Catalogue
from bashcheck.rules.base import Rule
from bashcheck.rules.registry import RULE_CLASSES
from bashcheck.version import VERSION
from tests.helpers import TESTDATA

BUILT = len(RULE_CLASSES)

# a script that conforms to every rule: the small reference script of
# the comfort corpus
GOOD = Path(TESTDATA, "comfort", "hello.sh").read_bytes()
BAD = b"f() {\n    echo $x\n}\n"


def run(argv, files=None):
    """Run the command line in memory.

    Args:
        argv: The arguments.
        files: The files, by path.

    Returns:
        The exit status and what was printed.
    """
    files = files or {}
    out, err = io.StringIO(), io.StringIO()

    def read(name):
        try:
            return files[name]
        except KeyError:
            raise FileNotFoundError(
                2, "No such file or directory", name
            ) from None

    code = cli.main(argv, out, err, read)
    return code, out.getvalue(), err.getvalue()


class Check(unittest.TestCase):
    def test_a_conforming_file_exits_0(self):
        code, out, err = run(
            ["check", "--root", "/r", "/r/a.sh"], {"/r/a.sh": GOOD}
        )
        self.assertEqual((code, err), (0, ""))
        self.assertIn("a.sh conforms to the Bash standard, version 9.", out)

    def test_a_file_that_does_not_conform_exits_1(self):
        code, out, _ = run(
            ["check", "--root", "/r", "/r/a.sh"], {"/r/a.sh": BAD}
        )
        self.assertEqual(code, 1)
        self.assertIn("a.sh:2:1  BSH-FMT-001", out)
        self.assertIn("does not conform", out)

    def test_json_form(self):
        code, out, _ = run(
            ["check", "--root", "/r", "--format", "json", "/r/a.sh"],
            {"/r/a.sh": BAD},
        )
        data = json.loads(out)
        self.assertEqual(
            (code, data["result"], data["files"][0]["path"]),
            (1, "fail", "a.sh"),
        )
        self.assertEqual(
            [
                (
                    finding["rule"],
                    finding["location"]["line"],
                    finding["location"]["column"],
                )
                for finding in data["files"][0]["findings"]
                if finding["rule"].split("-")[1]
                in ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")
            ],
            [
                ("BSH-FMT-001", 2, 1),
                ("BSH-BAN-012", 2, 5),
                ("BSH-QUO-001", 2, 10),
                ("BSH-QUO-003", 2, 10),
            ],
        )
        self.assertEqual(data["rulesChecked"], BUILT)

    def test_the_text_form_is_the_default(self):
        _, text, _other = run(
            ["check", "--root", "/r", "/r/a.sh"], {"/r/a.sh": GOOD}
        )
        self.assertTrue(
            text.startswith(
                f"bash-check {VERSION} | Bash standard version 9 | "
                "constitution version 1"
            )
        )

    def test_several_files_are_reported_in_path_order(self):
        _, out, _other = run(
            [
                "check",
                "--root",
                "/r",
                "--format",
                "json",
                "/r/b.sh",
                "/r/a.sh",
            ],
            {"/r/a.sh": GOOD, "/r/b.sh": GOOD},
        )
        self.assertEqual(json.loads(out)["inputs"], ["a.sh", "b.sh"])

    def test_a_configuration_tunes_a_threshold(self):
        long_line = b"echo " + b"a" * 120 + b"\n"
        files = {"/r/a.sh": long_line, "/r/c.conf": b"max_line_length = 200\n"}
        _, out, _other = run(
            [
                "check",
                "--root",
                "/r",
                "--config",
                "/r/c.conf",
                "--format",
                "json",
                "/r/a.sh",
            ],
            files,
        )
        self.assertEqual(json.loads(out)["config"]["max_line_length"], 200)

    def test_a_configuration_cannot_name_a_rule(self):  # AC8
        files = {"/r/a.sh": GOOD, "/r/c.conf": b"BSH-QUO-001 = 0\n"}
        code, _, err = run(
            ["check", "--root", "/r", "--config", "/r/c.conf", "/r/a.sh"],
            files,
        )
        self.assertEqual(code, 2)
        self.assertIn("not a threshold", err)


class UsageAndInputErrors(unittest.TestCase):
    def test_exit_2_cases(self):
        cases = {
            "no command": [],
            "no root": ["check", "a.sh"],
            "no files": ["check", "--root", "/r"],
            "bad format": ["check", "--root", "/r", "--format", "xml", "a.sh"],
            "unknown option": ["check", "--root", "/r", "--bogus", "a.sh"],
            "unknown command": ["frobnicate"],
            "unreadable file": ["check", "--root", "/r", "/r/missing.sh"],
            "outside root": ["check", "--root", "/r", "/elsewhere/a.sh"],
            "missing config": [
                "check",
                "--root",
                "/r",
                "--config",
                "/r/none.conf",
                "/r/a.sh",
            ],
        }
        for name, argv in cases.items():
            with self.subTest(case=name):
                code, out, err = run(
                    argv, {"/r/a.sh": GOOD, "/elsewhere/a.sh": GOOD}
                )
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertTrue(err.strip())

    def test_help_exits_0(self):
        code, out, _ = run(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("check", out)

    def test_an_input_error_names_the_file(self):
        _, _other, err = run(["check", "--root", "/r", "/r/missing.sh"])
        self.assertIn("missing.sh", err)


class InternalErrors(unittest.TestCase):
    def run_with_a_failing_rule(self, extra=()):
        class Boom(Rule):
            rule_id = "BSH-QUO-001"

            def check(self, source, config):
                raise RuntimeError("boom")

        with mock.patch.object(cli, "all_rules", return_value=[Boom()]):
            return run(
                ["check", "--root", "/r", *extra, "/r/a.sh"],
                {"/r/a.sh": GOOD},
            )

    def test_a_rule_that_raises_exits_3_and_says_so(self):
        code, out, err = self.run_with_a_failing_rule()
        self.assertEqual(code, 3)
        self.assertIn("a.sh: NO VERDICT.", out)
        self.assertNotIn("conforms", out)
        self.assertIn("internal error", err)
        self.assertIn("rule BSH-QUO-001 failed (RuntimeError: boom", err)
        self.assertIn("on a.sh", err)

    def test_the_json_form_says_incomplete_and_exits_3(self):
        code, out, _ = self.run_with_a_failing_rule(["--format", "json"])
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(out)["result"], "incomplete")


class Rules(unittest.TestCase):
    def test_text_lists_every_rule_and_whether_it_has_code(self):  # AC5
        code, out, _ = run(["rules"])
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertEqual(
            lines[0],
            "Bash standard version 9 | constitution version 1 | 177 rules, "
            + str(BUILT)
            + " implemented",
        )
        rows = [line for line in lines if "BSH-" in line]
        self.assertEqual(len(rows), 177)
        self.assertTrue(
            any(line.startswith("  BSH-FMT-001  P3,P4   ") for line in rows)
        )  # built: a space
        self.assertIn("- = not yet implemented.", out)

    def test_json_form_has_the_documented_shape(self):
        _, out, _other = run(["rules", "--format", "json"])
        data = json.loads(out)
        self.assertEqual(
            list(data), ["standard", "constitutionVersion", "rules"]
        )
        self.assertEqual(len(data["rules"]), 177)
        self.assertEqual(
            sum(entry["implemented"] for entry in data["rules"]), BUILT
        )
        self.assertEqual(
            list(data["rules"][0]),
            [
                "id",
                "principles",
                "text",
                "why",
                "fix",
                "profile",
                "tiers",
                "implemented",
            ],
        )

    def test_explain(self):
        for name in ("FMT-001", "BSH-FMT-001"):
            code, out, _ = run(["explain", name])
            self.assertEqual(code, 0)
            self.assertTrue(
                out.startswith(
                    "BSH-FMT-001  (P3 Readable by the next "
                    "person, P4 Consistent across the codebase)\n"
                )
            )
            for part in (
                "  Rule: ",
                "  Why: ",
                "  Fix: ",
                "  Applies to: all scripts; file and fragment",
                "  Status: implemented",
            ):
                self.assertIn(part, out)

    def test_no_rule_is_marked_as_missing_its_code(self):
        """Show that every rule has code.

        Every rule has code, so no row of the list starts with the dash
        that means `not yet implemented`.
        """
        _, out, _other = run(["rules"])
        self.assertEqual(
            [line for line in out.splitlines() if line.startswith("- BSH-")],
            [],
        )
        for rule in ("FMT-001", "OBS-008", "LIB-004"):
            with self.subTest(rule=rule):
                self.assertIn("Status: implemented", run(["explain", rule])[1])

    def test_a_rule_without_code_would_be_marked_and_explained_as_such(self):
        """Mark and explain a rule that has no code.

        The marker is kept for a catalogue that is ahead of its code.
        Shown here on a catalogue with one rule's code taken away, so
        the path is tested and does not depend on how many rules happen
        to have code.
        """

        catalogue = Catalogue.load()
        items = describe.entries(
            catalogue, {rule.id for rule in catalogue.rules} - {"BSH-FMT-001"}
        )
        listing = describe.list_text(catalogue, items)
        self.assertIn(
            f"{len(items)} rules, {len(items) - 1} implemented", listing
        )
        self.assertEqual(
            [
                line.split()[1]
                for line in listing.splitlines()
                if line.startswith("- BSH-")
            ],
            ["BSH-FMT-001"],
        )
        self.assertIn(
            "Status: not yet implemented",
            describe.explain_text(describe.find(items, "FMT-001")),
        )
        self.assertIn(
            "Status: implemented\n",
            describe.explain_text(describe.find(items, "FMT-002")),
        )

    def test_explain_json(self):
        _, out, _other = run(["explain", "--format", "json", "FMT-001"])
        self.assertEqual(json.loads(out)["id"], "BSH-FMT-001")

    def test_explain_an_unknown_rule_is_a_usage_error(self):
        code, _, err = run(["explain", "FMT-999"])
        self.assertEqual(code, 2)
        self.assertIn("no rule", err)


class Version(unittest.TestCase):
    def test_prints_the_versions_that_define_the_law_applied(self):
        code, out, _ = run(["version"])
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            f"bash-check {VERSION}\nBash standard version 9\nconstitution "
            f"version 1\n"
            "parser bashcheck.outline 1\nrules implemented "
            + str(BUILT)
            + " of 177\n",
        )
