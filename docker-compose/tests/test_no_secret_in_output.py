# python-kind: test
"""A finding names the variable or key, never its value.

See Compose decision 007 and the security review of 21 November 2026.
The verdict goes to terminals, CI logs, the plugin hook (and so to the
model) and stored JSON. A secret that sits in a value must never be
printed back. The test plants one marker in every kind of value
position, runs the whole checker, and requires that the marker appears
in no output: text, JSON or standard error.
"""

from __future__ import annotations

import io
from pathlib import Path
import tempfile
import unittest

from composecheck import cli

MARK = "S3NTINEL-7731-DO-NOT-ECHO"

FILE = f"""# compose-kind: complete
services:
  web:
    image: example/web:{MARK}
    command: ["app", "--password={MARK}", "API_TOKEN={MARK}"]
    entrypoint: "run DB_PASSWORD={MARK}"
    build:
      context: .
      args:
        BUILD_TOKEN: {MARK}
    ports:
      - "{MARK}:80"
      - "${{WEB_PORT}}:{MARK}"
      - "${{BAD_PORT:-{MARK}}}:80"
    environment:
      DB_PASSWORD: {MARK}
      API_KEY: ${{API_KEY:-{MARK}}}
      POSTGRES_USER: {MARK}
      DB_HOST: {MARK}
      CACHE_PORT: {MARK}
      BROKEN: ${{{MARK}:bad}}
      ALSO_BROKEN: $NOT_BRACED_{MARK}
    labels:
      tier: {MARK}
      com.docker.compose.x: {MARK}
    healthcheck:
      test: ["CMD", "check", "--token={MARK}"]
    volumes:
      - /srv/{MARK}:/data
    secrets:
      - missing
"""
ENV = f"WEB_PORT={MARK}\nBAD_PORT={MARK}\n"


class NothingSecretIsEchoed(unittest.TestCase):
    def run_cli(self, fmt):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.yaml").write_text(FILE, encoding="utf-8")
            (root / ".env").write_text(ENV, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", folder, "--format", fmt, "a.yaml"],
                out=out,
                err=err
            )
        return code, out.getvalue(), err.getvalue()

    def test_text_output_never_carries_a_value(self):
        code, out, err = self.run_cli("text")
        self.assertEqual(code, 1)
        self.assertNotIn(MARK, out)
        self.assertNotIn(MARK, err)

    def test_json_output_never_carries_a_value(self):
        code, out, err = self.run_cli("json")
        self.assertEqual(code, 1)
        self.assertNotIn(MARK, out)
        self.assertNotIn(MARK, err)

    def test_the_file_does_get_findings_so_the_test_means_something(self):
        _, out, _ = self.run_cli("text")
        for rule in (
            "CMP-SECRET-005", "CMP-SECRET-007", "CMP-ENV-005", "CMP-ENV-001"
        ):
            self.assertIn(rule, out)
