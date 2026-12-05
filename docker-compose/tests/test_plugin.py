# python-kind: test
"""The Claude plugin (decision 012, as decision 019 for Bash).

It covers what the build produces, and what the wrapper does in each
mode. The wrapper runs in a separate process, as Claude Code runs it.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from composecheck.version import __version__
from tools import build_plugin

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"
FAILING = ROOT / "testdata" / "reference" / "invalid"
TIMEOUT = 120


def _unfinished_run(main, arguments, record):
    """Run the wrapper with a checker that never finishes.

    Args:
        main: The wrapper's `main`.
        arguments: The arguments of the run.
        record: The text on standard input.

    Returns:
        The exit code, (stdout, stderr) and the options of the run.
    """
    out, err = io.StringIO(), io.StringIO()
    stopped = subprocess.TimeoutExpired("check", 600)
    with mock.patch(
        "subprocess.run", side_effect=stopped
    ) as ran, mock.patch.dict(
        os.environ, {"COMPOSECHECK_HOOK": "1"}
    ), mock.patch(
        "sys.stdin", io.StringIO(record)
    ), contextlib.redirect_stdout(
        out
    ), contextlib.redirect_stderr(
        err
    ):
        code = main(arguments)
    return code, (out.getvalue(), err.getvalue()), ran.call_args[1]


class ThePluginBuild(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name) / "plugin"
        self.digest = build_plugin.build(str(self.out))
        self.plugin = self.out / "compose-standard"

    def tearDown(self):
        self._dir.cleanup()

    def wrapper(self, *arguments, stdin=None, env=None, cwd=None):
        environment = dict(os.environ)
        environment.pop("COMPOSECHECK_HOOK", None)
        environment.update(env or {})
        return subprocess.run(
            [
                sys.executable,
                str(self.plugin / "bin" / "check.py"),
                *arguments
            ],
                              input=stdin,
                              capture_output=True,
                              text=True,
                              env=environment,
                              cwd=cwd or str(self.out),
            check=False,
            timeout=TIMEOUT,
        )

    def test_the_build_has_the_parts_of_a_plugin(self):
        for relative in [
            ".claude-plugin/marketplace.json",
            "compose-standard/.claude-plugin/plugin.json",
            "compose-standard/bin/check.py",
            "compose-standard/bin/composecheck.pyz",
            "compose-standard/bin/composecheck.pyz.sha256",
            "compose-standard/data/stages.json",
            "compose-standard/hooks/hooks.json",
            "compose-standard/skills/compose-standard/SKILL.md",
            "compose-standard/skills/compose-check/SKILL.md",
            "compose-standard/skills/compose-standard/references/standard.md",
            "compose-standard/skills/compose-standard/references/examples/"
            "small.yaml",
            "compose-standard/skills/compose-standard/references/examples/."
            "env.example",
        ]:
            with self.subTest(part=relative):
                self.assertTrue((self.out / relative).is_file())

    def test_the_wrapper_is_pinned_to_the_built_checker(self):
        wrapper = (
            self.plugin / "bin" / "check.py"
        ).read_text(encoding="utf-8")
        self.assertIn(f'EXPECTED_SHA256 = "{self.digest}"', wrapper)
        checker = (self.plugin / "bin" / "composecheck.pyz").read_bytes()
        self.assertEqual(
            hashlib.sha256(checker).hexdigest(), self.digest
        )

    def test_the_stage_table_names_every_rule_with_a_stage(self):
        stages = json.loads(
            (self.plugin / "data" / "stages.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(stages), 43)
        self.assertTrue(set(stages.values()) <= {1, 2, 3, 4})

    def test_the_plugin_version_is_the_checker_version_family(self):
        plugin = json.loads(
            (
                self.plugin / ".claude-plugin" / "plugin.json"
            ).read_text(encoding="utf-8")
        )
        marketplace = json.loads(
            (
                self.out / ".claude-plugin" / "marketplace.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(
            plugin["version"], marketplace["plugins"][0]["version"]
        )
        self.assertTrue(
            plugin["version"].startswith(__version__.rsplit(".", 1)[0])
        )

    def test_each_skill_has_a_name_and_a_description(self):
        for skill in ("compose-standard", "compose-check"):
            text = (
                self.plugin / "skills" / skill / "SKILL.md"
            ).read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertTrue(
                    text.startswith("---\nname: " + skill + "\ndescription: ")
                )

    def test_the_build_is_reproducible(self):
        again = Path(self._dir.name) / "again"
        self.assertEqual(build_plugin.build(str(again)), self.digest)


class TheWrapper(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name) / "plugin"
        build_plugin.build(str(self.out))
        self.wrapper = self.out / "compose-standard" / "bin" / "check.py"

    def tearDown(self):
        self._dir.cleanup()

    def run_wrapper(self, *arguments, stdin=None, env=None):
        environment = dict(os.environ)
        environment.pop("COMPOSECHECK_HOOK", None)
        environment.update(env or {})
        return subprocess.run(
            [sys.executable, str(self.wrapper), *arguments], input=stdin,
                              capture_output=True,
                              text=True,
                              env=environment,
                              cwd=str(self.out),
            check=False,
            timeout=TIMEOUT,
        )

    def test_a_checker_that_does_not_finish_gives_no_verdict(self):
        main = runpy.run_path(str(self.wrapper))["main"]
        written = str(COMFORT / "small.yaml")
        record = json.dumps({"tool_input": {"file_path": written}})
        message = (
            "check.py: the checker did not finish within 600 seconds, "
            "so there is no verdict\n"
        )
        for arguments, expected in (
            (["--root", str(COMFORT), "small.yaml"], 3),
            (["--plan", "--root", str(COMFORT), "small.yaml"], 3),
            (["--hook"], 2),
        ):
            with self.subTest(arguments=arguments[0]):
                code, printed, options = _unfinished_run(
                    main, arguments, record
                )
                self.assertEqual((code, printed), (expected, ("", message)))
                self.assertEqual(
                    (options["timeout"], options["check"]), (600, False)
                )

    def test_a_conforming_file_exits_zero_with_the_json_verdict(self):
        result = self.run_wrapper(
            "--root", str(COMFORT), "--env-file", ".env.example", "small.yaml"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["result"], "conforms")

    def test_the_plan_groups_each_finding_by_stage_and_rule(self):
        testdata = ROOT / "testdata"
        result = self.run_wrapper(
            "--root", str(testdata), "--env-file", "comfort/.env.example",
                                  "--plan",
                                  "reference/invalid/02-unknown-service-key."
                                  "yaml"
                              )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(
            "Stage 1 (Input) CMP-STRUCT-002: 1 finding(s)", result.stdout
        )
        self.assertIn(
            "reference/invalid/02-unknown-service-key.yaml:5:5", result.stdout
        )

    def test_without_an_env_file_the_port_rule_says_so(self):
        result = self.run_wrapper("--root", str(COMFORT), "small.yaml")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("has no value", result.stdout)

    def test_a_file_outside_the_root_is_an_input_error(self):
        result = self.run_wrapper("small.yaml")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_a_damaged_checker_is_exit_three(self):
        checker = self.out / "compose-standard" / "bin" / "composecheck.pyz"
        checker.write_bytes(checker.read_bytes() + b"x")
        result = self.run_wrapper(
            "--root", str(COMFORT), "--env-file", ".env.example", "small.yaml"
        )
        self.assertEqual(result.returncode, 3)
        self.assertIn("does not match", result.stderr)

    def test_the_hook_does_nothing_unless_switched_on(self):
        payload = json.dumps(
            {
                "tool_input":
                    {"file_path": str(FAILING / "02-unknown-service-key.yaml")}
            }
        )
        result = self.run_wrapper("--hook", stdin=payload)
        self.assertEqual(
            (result.returncode, result.stdout, result.stderr), (0, "", "")
        )

    def test_the_hook_checks_a_written_file_when_switched_on(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "compose.yaml"
            target.write_text(
                "# compose-kind: complete\nservices:\n  web:\n    imag: "
                "nginx\n",
                encoding="utf-8"
            )
            (Path(folder) / ".env").write_text("A=1\n", encoding="utf-8")
            payload = json.dumps({"tool_input": {"file_path": str(target)}})
            result = self.run_wrapper(
                "--hook", stdin=payload, env={"COMPOSECHECK_HOOK": "1"}
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("CMP-STRUCT-002", result.stderr)

    def test_the_hook_finds_the_env_file_beside_the_file(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "compose.yaml"
            target.write_text(
                "# compose-kind: complete\nservices:\n  web:\n    image: "
                "nginx\n"
                              "    ports:\n      - "
                              "\"${WEB_PORT}:${WEB_CONTAINER_PORT}\"\n",
                              encoding="utf-8"
                          )
            (Path(folder) / ".env").write_text(
                "WEB_PORT=8080\nWEB_CONTAINER_PORT=80\n", encoding="utf-8"
            )
            payload = json.dumps({"tool_input": {"file_path": str(target)}})
            result = self.run_wrapper(
                "--hook", stdin=payload, env={"COMPOSECHECK_HOOK": "1"}
            )
        self.assertEqual(
            (result.returncode, result.stdout, result.stderr), (0, "", "")
        )

    def test_the_hook_does_nothing_when_the_path_is_not_text(self):
        for given in ({"file_path": None}, {"file_path": 7}, {}):
            with self.subTest(given=given):
                result = self.run_wrapper(
                    "--hook",
                    stdin=json.dumps({"tool_input": given}),
                    env={"COMPOSECHECK_HOOK": "1"},
                )
                self.assertEqual(
                    (result.returncode, result.stdout, result.stderr),
                    (0, "", ""),
                )

    def test_verify_compares_the_checker_with_a_published_checksum(self):
        digest = (
            self.out / "compose-standard" / "bin" / "composecheck.pyz.sha256"
        ).read_text(encoding="utf-8").split()[0]
        self.assertEqual(self.run_wrapper("--verify", digest).returncode, 0)
        self.assertEqual(self.run_wrapper("--verify", "0" * 64).returncode, 3)
        self.assertEqual(
            self.run_wrapper("--verify", "not-a-digest").returncode, 2
        )
