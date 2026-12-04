# python-kind: test
"""Test that a finding never prints the value of a secret.

A finding names the variable or key, never its value (security review,
21 November 2026).

The verdict goes to terminals, CI logs, the plugin hook (and so to the
model) and stored JSON. A secret that sits in a script must never be
printed back. The test plants one marker in every kind of value
position, runs the whole checker, and requires that the marker appears
in no output: text, JSON or standard error.
"""
import io
from pathlib import Path
import tempfile
import unittest

from bashcheck import cli

MARK = "S3NTINEL-7731-DO-NOT-ECHO"

SCRIPT = (
    f"""#!/usr/bin/env bash
# script-kind: executable
# Purpose: Plant a marker.
# Usage: plant.sh
# Requires: curl
# Exit codes: 0 success
readonly DB_PASSWORD="{MARK}"
readonly API_KEY="${{API_KEY:-{MARK}}}"
export TOKEN={MARK}
declare s_secret={MARK}
password="{MARK}"
curl --header "Authorization: Bearer ${{password}}" """
    f""""https://user:{MARK}@example.com/{MARK}"
mysql --password="${{DB_PASSWORD}}" db
log INFO "the token is ${{TOKEN}} and {MARK}"
die 1 "bad ${{password}}"
eval "echo {MARK}"
echo `echo {MARK}`
if [ "{MARK}" = x ]; then echo "{MARK}"; fi
function bad_{MARK.lower().replace('-', '_')} {{ :; }}
x1() {{ echo "{MARK}"; }}
"""
)
BROKEN = f"""#!/usr/bin/env bash
readonly DB_PASSWORD="{MARK}
case {MARK} in
"""


class NothingSecretIsEchoed(unittest.TestCase):
    def run_cli(self, fmt, text):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.sh").write_text(text, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                [
                    "check",
                    "--root",
                    folder,
                    "--format",
                    fmt,
                    str(Path(folder) / "a.sh"),
                ],
                stdout=out,
                stderr=err,
            )
        return code, out.getvalue(), err.getvalue()

    def test_a_script_full_of_secrets_never_gets_one_printed_back(self):
        for fmt in ("text", "json"):
            for name, text in (("planted", SCRIPT), ("unparseable", BROKEN)):
                with self.subTest(format=fmt, script=name):
                    code, out, err = self.run_cli(fmt, text)
                    self.assertEqual(code, 1)
                    self.assertNotIn(MARK, out)
                    self.assertNotIn(MARK, err)

    def test_the_planted_script_does_get_findings_so_the_test_means_something(
        self,
    ):
        _, out, _other = self.run_cli("text", SCRIPT)
        for rule in ("BSH-CFG-001", "BSH-SEC-005", "BSH-OBS-007"):
            self.assertIn(rule, out)
