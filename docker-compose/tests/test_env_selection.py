# python-kind: test
"""Which env file a checked file uses (decision 013).

It is .env beside the file, then default.env beside it, then none; an
override with --env-file applies to every file; the env file stays
inside the root.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile
import unittest

from composecheck import cli, sources
from composecheck.exits import InputError

GOOD = "# compose-kind: complete\nservices:\n  web:\n    image: nginx\n"
PORTS = (
    "# compose-kind: complete\nservices:\n  web:\n    image: nginx\n    "
    "ports:\n      - \"${WEB_PORT}:${WEB_CONTAINER_PORT}\"\n"
)


class _Folder(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def _write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _run_cli(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            ["check", "--root", str(self.root), *arguments], out=out, err=err
        )
        return code, out.getvalue(), err.getvalue()


class TheEnvFileChoice(_Folder):
    """The env file chosen for each file."""

    def test_dot_env_beside_the_file_is_used(self):
        self._write("app/.env", "WEB_PORT=8080\n")
        self.assertEqual(
            sources.environment_for(self.root, "app/compose.yaml", None),
                         ("app/.env", {"WEB_PORT": "8080"}))

    def test_default_env_is_used_when_there_is_no_dot_env(self):
        self._write("app/default.env", "WEB_PORT=9090\n")
        self.assertEqual(
            sources.environment_for(self.root, "app/compose.yaml", None),
                         ("app/default.env", {"WEB_PORT": "9090"}))

    def test_dot_env_wins_over_default_env(self):
        self._write("app/.env", "WEB_PORT=8080\n")
        self._write("app/default.env", "WEB_PORT=9090\n")
        self.assertEqual(
            sources.environment_for(self.root, "app/compose.yaml", None)[1],
            {"WEB_PORT": "8080"}
        )

    def test_no_env_file_means_no_values(self):
        self.assertEqual(
            sources.environment_for(self.root, "compose.yaml", None),
            (None, {})
        )

    def test_the_env_file_is_taken_from_the_files_own_folder(self):
        self._write(".env", "WEB_PORT=1\n")
        self._write("other/compose.yaml", GOOD)
        self.assertEqual(
            sources.environment_for(self.root, "other/compose.yaml", None),
            (None, {})
        )

    def test_an_override_applies_to_every_file(self):
        self._write("app/.env", "WEB_PORT=8080\n")
        self._write("shared.env", "WEB_PORT=7000\n")
        self.assertEqual(
            sources.environment_for(
                self.root, "app/compose.yaml", "shared.env"
            ),
                         ("shared.env", {"WEB_PORT": "7000"}))

    def test_an_override_outside_the_root_is_an_input_error(self):
        with self.assertRaises(InputError):
            sources.environment_for(
                self.root, "compose.yaml", "../outside.env"
            )


class TheEnvFileOnTheCommandLine(_Folder):
    """The choice as the command line makes it."""

    def test_the_cli_runs_without_an_env_file_option(self):
        self._write("app/compose.yaml", GOOD)
        code, out, _ = self._run_cli("--format", "json", "app/compose.yaml")
        self.assertEqual(
            (code, json.loads(out)["header"]["envFiles"]), (0, [])
        )

    def test_the_cli_lists_the_env_files_it_used(self):
        self._write("app/.env", "WEB_PORT=8080\nWEB_CONTAINER_PORT=80\n")
        self._write("app/compose.yaml", PORTS)
        self._write(
            "two/default.env", "WEB_PORT=8081\nWEB_CONTAINER_PORT=80\n"
        )
        self._write("two/compose.yaml", PORTS)
        code, out, _ = self._run_cli(
            "--format", "json", "app/compose.yaml", "two/compose.yaml"
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(out)["header"]["envFiles"],
            ["app/.env", "two/default.env"]
        )

    def test_with_no_env_file_the_port_rule_says_so(self):
        self._write("compose.yaml", PORTS)
        code, out, _ = self._run_cli("compose.yaml")
        self.assertEqual(code, 1)
        self.assertIn("`WEB_PORT` has no value in the env file", out)

    def test_two_files_in_one_folder_share_its_env_file_and_list_it_once(self):
        self._write("app/.env", "WEB_PORT=8080\nWEB_CONTAINER_PORT=80\n")
        self._write("app/one.yaml", PORTS)
        self._write("app/two.yaml", PORTS)
        code, out, _ = self._run_cli(
            "--format", "json", "app/one.yaml", "app/two.yaml"
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["header"]["envFiles"], ["app/.env"])

    def test_a_missing_file_argument_is_a_usage_error(self):
        code = self._run_cli()[0]
        self.assertEqual(code, 2)

    def test_an_override_is_used_for_every_file_on_the_command_line(self):
        self._write("a/compose.yaml", PORTS)
        self._write("b/compose.yaml", PORTS)
        self._write("shared.env", "WEB_PORT=8080\nWEB_CONTAINER_PORT=80\n")
        code = self._run_cli(
            "--env-file", "shared.env", "a/compose.yaml", "b/compose.yaml"
        )[0]
        self.assertEqual(code, 0)
