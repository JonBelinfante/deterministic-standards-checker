# python-kind: test
"""Determinism (PRD AC1, AC2; test strategy section 2).

The same input gives byte-identical output on repeat, in any file order,
from any working directory, and under any locale or environment.
"""

from __future__ import annotations

import io
import os
from pathlib import Path
import tempfile
import unittest

from composecheck import cli

CLEAN = b"# compose-kind: complete\nservices:\n  web:\n    image: nginx\n"
BOM = b"\xef\xbb\xbf" + CLEAN


class TheOutput(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / ".env").write_bytes(b"A=1\n")
        (self.root / "a.yaml").write_bytes(BOM)
        (self.root / "b.yaml").write_bytes(CLEAN)
        (self.root / "c.yaml").write_bytes(b"services:\n")
        self.here = os.getcwd()

    def tearDown(self):
        os.chdir(self.here)
        self._dir.cleanup()

    def run_check(self, names, fmt="json"):
        out, err = io.StringIO(), io.StringIO()
        args = [
            "check",
            "--root",
            str(self.root),
            "--env-file",
            ".env",
            "--format",
            fmt,
            *names
        ]
        code = cli.main(args, out=out, err=err)
        return code, out.getvalue()

    def test_repeat_runs_are_byte_identical(self):
        names = ["a.yaml", "b.yaml", "c.yaml"]
        runs = {self.run_check(names) for _ in range(5)}
        self.assertEqual(len(runs), 1)

    def test_file_order_does_not_change_the_verdict(self):
        forward = self.run_check(["a.yaml", "b.yaml", "c.yaml"])
        shuffled = self.run_check(["c.yaml", "a.yaml", "b.yaml"])
        self.assertEqual(forward, shuffled)

    def test_the_working_directory_does_not_change_the_verdict(self):
        here = self.run_check(["a.yaml", "b.yaml"])
        os.chdir(tempfile.gettempdir())
        elsewhere = self.run_check(["a.yaml", "b.yaml"])
        self.assertEqual(here, elsewhere)

    def test_the_locale_and_environment_do_not_change_the_verdict(self):
        keys = ("LANG", "LC_ALL", "HOME", "PWD", "COMPOSECHECK_TEST")
        saved = {key: os.environ.get(key) for key in keys}
        try:
            os.environ.update(
                {
                    "LANG": "de_DE.UTF-8",
                    "LC_ALL": "de_DE.UTF-8",
                    "HOME": "/nowhere",
                               "PWD": "/nowhere", "COMPOSECHECK_TEST": "1"})
            odd = self.run_check(["a.yaml", "b.yaml"])
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        self.assertEqual(odd, self.run_check(["a.yaml", "b.yaml"]))

    def test_text_output_is_stable_too(self):
        self.assertEqual(
            self.run_check(["a.yaml"], fmt="text"),
            self.run_check(["a.yaml"], fmt="text")
        )
