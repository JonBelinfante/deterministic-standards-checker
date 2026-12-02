# python-kind: test
"""Safety (PRD AC3, AC12; test strategy section 3): a checked file is never run, sourced or followed, nothing is written,
and an env_file: named by a file is never read."""

from __future__ import annotations

import io
import os
from pathlib import Path
import tempfile
import unittest

from composecheck import cli

HOSTILE = (
    b"# compose-kind: complete\n"
    b"services:\n"
    b"  web:\n"
    b"    image: nginx\n"
    b"    command: touch ./pwned\n"
    b"    env_file: secret.env\n"
    b"    healthcheck:\n"
    b"      test: [\"CMD\", \"sh\", \"-c\", \"echo hunter2 > ./leak\"]\n"
    b"include:\n"
    b"  - other.yaml\n"
)


class TheSafety(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / ".env").write_bytes(b"A=1\n")
        (self.root / "hostile.yaml").write_bytes(HOSTILE)
        (self.root / "secret.env").write_bytes(b"DB_PASSWORD=hunter2\n")

    def tearDown(self):
        self._dir.cleanup()

    def listing(self):
        return sorted(
            str(path.relative_to(self.root)) for path in self.root.rglob("*")
        )

    def run_check(self):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            [
                "check",
                "--root",
                str(self.root),
                "--env-file",
                ".env",
                "hostile.yaml"
            ],
            out=out,
            err=err
        )
        return code, out.getvalue(), err.getvalue()

    def test_nothing_in_the_file_is_executed(self):
        self.run_check()
        self.assertFalse((self.root / "pwned").exists())
        self.assertFalse((self.root / "leak").exists())

    def test_no_file_is_created_modified_or_deleted(self):
        before = self.listing()
        contents = {
            name: (self.root / name).read_bytes() for name in before
            if (self.root / name).is_file()
        }
        self.run_check()
        self.assertEqual(self.listing(), before)
        for name, data in contents.items():
            self.assertEqual((self.root / name).read_bytes(), data)

    def test_the_env_file_named_inside_a_file_is_never_read_or_printed(self):
        code, out, err = self.run_check()
        self.assertNotIn("hunter2", out + err)

    def test_the_include_target_is_not_followed(self):
        code, out, err = self.run_check()
        self.assertNotIn("other.yaml", err)
        self.assertEqual(err, "")


class TheNoWaivers(unittest.TestCase):
    """F5: no inline waiver or disable comment has any effect on a verdict."""

    def test_a_disable_comment_does_not_hide_a_finding(self):
        import io
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".env").write_bytes(b"A=1\n")
            (root / "a.yaml").write_bytes(
                b"# composecheck-disable CMP-STRUCT-005\nservices:\n  web:\n  "
                b"  image: x\n"
            )
            out = io.StringIO()
            code = cli.main(
                ["check", "--root", str(root), "--env-file", ".env", "a.yaml"],
                out=out,
                err=io.StringIO()
            )
        self.assertEqual(code, 1)
        self.assertIn("CMP-STRUCT-005", out.getvalue())
