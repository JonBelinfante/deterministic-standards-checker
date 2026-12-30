# python-kind: test
"""The command line (C-5): commands, exit codes, configuration."""

import io
import json
from pathlib import Path
import tempfile
import types
import unittest
from unittest import mock

from javacheck import catalogue, cli, version
from javacheck.rules import base, registry

A_CLASS = b"// java-kind: library\nclass A {}\n"

DATA = catalogue.Catalogue(
    {
        "standard": {"name": "Java standard", "version": 1},
        "constitutionVersion": 1,
        "principles": [{"id": "P1", "name": "One"}],
        "rules": [
            {
                "id": "JAV-FAKE-001",
                "family": "FAKE",
                "stage": 1,
                "principles": ["P1"],
                "text": "Text one.",
                "why": "Why one.",
                "fix": "Fix one.",
                "profiles": ["A", "L", "T"],
            }
        ],
    }
)


class _Fake(base.Rule):
    rule_id = "JAV-FAKE-001"
    finds = False
    raises = False

    def check_source(self, source):
        if self.raises:
            raise KeyError("secret")
        found = (base.Finding(1, 1, "a thing"),) if self.finds else ()
        return base.report(found)


class _Finds(_Fake):
    finds = True


class _Raises(_Fake):
    raises = True


_SEEN: list[dict[str, int]] = []


class _Limits(_Fake):
    def check_source(self, source):
        _SEEN.append(self.limits.as_dict())
        return base.report(())


def _run(*argv: str, rules=None, data=None) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(list(argv), data=data, rules=rules, out=out, err=err)
    return code, out.getvalue(), err.getvalue()


class _Folder(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = Path(holder.name)
        (self.folder / "A.java").write_bytes(A_CLASS)

    def write(self, name: str, data: bytes) -> str:
        (self.folder / name).write_bytes(data)
        return str(self.folder / name)

    def check(self, *more: str, rules=None, name="A.java"):
        return _run(
            "check",
            "--root",
            str(self.folder),
            *more,
            name,
            rules=rules,
            data=DATA,
        )


class TheExitCodes(_Folder):
    """The exit code of each way a check can end."""

    def test_a_parser_that_raises_is_exit_3_and_no_verdict(self):
        self.write("B.java", b"// java-kind: library\nclass SECRET {}\n")
        with mock.patch(
            "javacheck.syntax.parse.parse", side_effect=IndexError("SECRET")
        ):
            code, text, err = self.check(rules=[_Fake()], name="B.java")
        self.assertEqual(code, 3)
        self.assertEqual(text, "")
        self.assertEqual(
            err,
            "javacheck: did not run: "
            "the parser failed on B.java (IndexError)\n",
        )

    def test_a_file_that_conforms_is_exit_0(self):
        code, text, _ = self.check(rules=[_Fake()])
        self.assertEqual(code, 0)
        self.assertIn("A.java (library): conforms to the Java standard", text)

    def test_a_file_that_does_not_conform_is_exit_1(self):
        code, text, _ = self.check(rules=[_Finds()])
        self.assertEqual(code, 1)
        self.assertIn("does not conform", text)

    def test_a_missing_file_is_exit_2(self):
        code, _, err = self.check(rules=[_Fake()], name="no.java")
        self.assertEqual(code, 2)
        self.assertIn("no.java", err)

    def test_a_root_that_is_not_a_directory_is_exit_2(self):
        code = _run(
            "check",
            "--root",
            str(self.folder / "A.java"),
            "A.java",
            rules=[],
            data=DATA,
        )[0]
        self.assertEqual(code, 2)

    def test_a_usage_error_is_exit_2(self):
        self.assertEqual(_run()[0], 2)
        self.assertEqual(_run("check", "x.java")[0], 2)

    def test_help_is_exit_0(self):
        self.assertEqual(_run("--help")[0], 0)

    def test_a_rule_that_raises_is_exit_3_and_no_verdict(self):
        code, text, err = self.check(rules=[_Raises()])
        self.assertEqual(code, 3)
        self.assertEqual(text, "")
        self.assertIn("did not run", err)
        self.assertNotIn("secret", err)


class TheFormat(_Folder):
    """The text and JSON reports."""

    def test_json_is_an_object_with_the_thresholds(self):
        code, text, _ = self.check("--format", "json", rules=[_Fake()])
        self.assertEqual(code, 0)
        header = json.loads(text)["header"]
        self.assertEqual(
            header["thresholds"],
            {
                "max_class_fields": 10,
                "max_class_methods": 15,
                "max_file_lines": 500,
            },
        )

    def test_text_is_the_default(self):
        text = self.check(rules=[_Fake()])[1]
        self.assertIn("thresholds: max_class_fields 10", text)


class TheCommands(unittest.TestCase):
    def test_version(self):
        code, text, _ = _run("version")
        self.assertEqual(
            (code, text), (0, f"javacheck {version.__version__}\n")
        )

    def test_rules_lists_each_rule_with_its_text(self):
        code, text, _ = _run("rules", data=DATA)
        self.assertEqual((code, text), (0, "JAV-FAKE-001  Text one.\n"))

    def test_explain_says_what_why_and_fix(self):
        code, text, _ = _run("explain", "JAV-FAKE-001", data=DATA)
        self.assertEqual(code, 0)
        for part in (
            "Rule: Text one.",
            "Why: Why one.",
            "Fix: Fix one.",
            "Principles: P1 One",
        ):
            self.assertIn(part, text)

    def test_explain_of_no_rule_is_exit_2(self):
        code, _, err = _run("explain", "JAV-NONE-001", data=DATA)
        self.assertEqual(code, 2)
        self.assertIn("JAV-NONE-001", err)

    def test_the_packaged_catalogue_and_rules_run(self):
        self.assertEqual(_run("rules")[0], 0)


class TheConfiguration(_Folder):
    """The configuration file and its effect on the verdict."""

    def test_a_config_changes_the_limits_in_the_verdict(self):
        path = self.write("c.cfg", b"# tune\nmax_file_lines = 700\n")
        text = self.check("--config", path, rules=[_Fake()])[1]
        self.assertIn("max_file_lines 700", text)

    def test_the_rules_are_built_with_the_limits(self):
        path = self.write("c.cfg", b"max_class_fields = 3\n")
        _SEEN.clear()
        families = (types.SimpleNamespace(RULES=(_Limits,)),)
        with mock.patch.object(registry, "FAMILIES", families):
            code = _run(
                "check",
                "--root",
                str(self.folder),
                "--config",
                path,
                "A.java",
                data=DATA,
            )[0]
        self.assertEqual(code, 0)
        self.assertEqual(_SEEN[0]["max_class_fields"], 3)

    def test_without_a_config_the_rules_get_the_defaults(self):
        _SEEN.clear()
        families = (types.SimpleNamespace(RULES=(_Limits,)),)
        with mock.patch.object(registry, "FAMILIES", families):
            _run("check", "--root", str(self.folder), "A.java", data=DATA)
        self.assertEqual(_SEEN[0]["max_class_fields"], 10)

    def test_a_rule_identifier_cannot_switch_a_rule_off(self):
        for line in (
            b"JAV-FAKE-001 = 0\n",
            b"JAV-FAKE-001 = off\n",
            b"disable = JAV-FAKE-001\n",
        ):
            path = self.write("c.cfg", line)
            code, text, err = self.check("--config", path, rules=[_Finds()])
            with self.subTest(line=line):
                self.assertEqual(code, 2)
                self.assertEqual(text, "")
                self.assertIn("config line 1", err)

    def test_a_bad_value_is_exit_2_and_is_not_printed_back(self):
        path = self.write("c.cfg", b"max_file_lines = 12x3\n")
        code, _, err = self.check("--config", path, rules=[_Fake()])
        self.assertEqual(code, 2)
        self.assertNotIn("12x3", err)

    def test_a_config_that_is_not_utf8_is_exit_2(self):
        path = self.write("c.cfg", b"max_file_lines = 5\n\xff\n")
        self.assertEqual(self.check("--config", path, rules=[])[0], 2)

    def test_a_missing_config_is_exit_2(self):
        code, _, err = self.check(
            "--config", str(self.folder / "none.cfg"), rules=[]
        )
        self.assertEqual(code, 2)
        self.assertIn("none.cfg", err)

    def test_there_is_no_option_that_names_a_rule(self):
        for option in ("--disable", "--enable", "--select", "--ignore"):
            self.assertEqual(self.check(option, "X", rules=[])[0], 2)
