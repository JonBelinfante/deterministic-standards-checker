# python-kind: test
"""Tests of roles.json and its loader, for every role and flavour."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, roles

ROOT = Path(__file__).resolve().parents[3]
AGENTS = ROOT / ".claude" / "agents"
ENCODING = "utf-8"
GATE_NAMES = {
    "architecture", "branch", "build", "changelog", "complexity", "docs",
    "golden", "run", "test",
}


class EveryRole(unittest.TestCase):
    def test_roles_are_the_agent_definitions_with_a_schema(self):
        found = {path.stem for path in AGENTS.glob("*.md")}
        found -= {"converter"}
        self.assertEqual(set(roles.load()), found)

    def test_each_role_has_a_schema_and_known_gates(self):
        for name, role in roles.load().items():
            with self.subTest(role=name):
                self.assertTrue(
                    (roles.SCHEMAS / f"{role.report_schema}.json").is_file()
                )
                self.assertLessEqual(set(role.gates), GATE_NAMES)
                self.assertGreater(role.size, 0)
                self.assertEqual(
                    role.progress_steps[0], "read the progress file"
                )

    def test_a_role_names_no_flavour(self):
        text = roles.ROLES_FILE.read_text(encoding=ENCODING).casefold()
        for flavour in common.load_flavours().values():
            with self.subTest(flavour=flavour.name):
                self.assertNotIn(flavour.package, text)
                self.assertNotIn(flavour.rule_prefix.casefold(), text)

    def test_commands_use_placeholders_for_the_flavour(self):
        for name, role in roles.load().items():
            for step in role.tools:
                with self.subTest(role=name, step=step["step"]):
                    self.assertNotIn("markdown", str(step["command"]))

    def test_required_tools_are_named_by_their_first_word(self):
        found = roles.get("release-engineer").required_tools()
        self.assertEqual(found, ["gate", "make py-release"])


class Refusals(unittest.TestCase):
    def _file(self, text):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "roles.json"
        path.write_text(text, encoding=ENCODING)
        return path

    def test_an_unknown_role(self):
        with self.assertRaises(common.UsageError) as caught:
            roles.get("cook")
        self.assertIn("architect", str(caught.exception))

    def test_a_file_that_is_not_json(self):
        with self.assertRaises(common.UsageError):
            roles.load(self._file("{"))

    def test_a_missing_file(self):
        with self.assertRaises(common.UsageError):
            roles.load(Path("/nonexistent/roles.json"))

    def test_a_role_with_a_missing_field(self):
        with self.assertRaises(common.UsageError) as caught:
            roles.load(self._file('{"a": {"gates": []}}'))
        self.assertIn("a has no report_schema", str(caught.exception))

    def test_a_role_with_a_missing_schema(self):
        record = json.loads(roles.ROLES_FILE.read_text(encoding=ENCODING))
        record["architect"]["report_schema"] = "nope"
        with self.assertRaises(common.UsageError) as caught:
            roles.load(self._file(json.dumps(record)))
        self.assertIn("missing schema", str(caught.exception))


class TheStepGraph(unittest.TestCase):
    def test_the_verifier_runs_the_gates_and_the_freeze_check_together(self):
        self.assertEqual(roles.get("verifier").waves(), [
            ["check the work", "check the freeze"], ["mutate"],
        ])

    def test_a_role_with_no_after_has_one_wave(self):
        self.assertEqual(len(roles.get("facts-builder").waves()), 1)

    def test_a_role_with_no_tools_has_no_wave(self):
        self.assertEqual(roles.get("clause-author").waves(), [])

    def test_an_after_that_names_a_later_step_is_refused(self):
        record = json.loads(roles.ROLES_FILE.read_text(encoding=ENCODING))
        record["verifier"]["tools"][0]["after"] = ["mutate"]
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "roles.json"
        path.write_text(json.dumps(record), encoding=ENCODING)
        with self.assertRaises(common.UsageError) as caught:
            roles.load(path)
        self.assertIn("not listed before it", str(caught.exception))


class TheCommand(unittest.TestCase):
    def _main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = roles.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_every_name(self):
        code, out, _ = self._main()
        self.assertEqual(code, 0)
        self.assertIn("rule-implementer", json.loads(out))

    def test_one_role(self):
        code, out, _ = self._main("verifier")
        self.assertEqual(code, 0)
        self.assertIn("golden", json.loads(out)["verifier"]["gates"])

    def test_the_waves_of_a_role(self):
        code, out, _ = self._main("verifier", "--waves")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[1], ["mutate"])

    def test_an_unknown_role(self):
        code, _, err = self._main("cook")
        self.assertEqual(code, 2)
        self.assertIn("unknown role", err)

    def test_run_as_a_script(self):
        with (
            mock.patch("sys.argv", ["roles"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_module("tools.agent_tools.roles", run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
