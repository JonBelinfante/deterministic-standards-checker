# python-kind: test
"""Line endings, encodings and paths (P2-13; PRD AC4).

The golden samples judge each rule; these tests check the whole run at
the command line: nothing crashes on bad bytes, and an outside-root path
is exit 2.
"""

from __future__ import annotations

import io
from pathlib import Path
import tempfile
import unittest

from composecheck import cli
from composecheck.exits import EXIT_DOES_NOT_CONFORM, EXIT_INPUT_ERROR

CLEAN = b"# compose-kind: complete\nservices:\n  web:\n    image: nginx\n"


class TheEncodingCases(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / ".env").write_bytes(b"A=1\n")

    def tearDown(self):
        self._dir.cleanup()

    def check(self, name, data):
        (self.root / name).write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            ["check", "--root", str(self.root), "--env-file", ".env", name],
            out=out,
            err=err
        )
        return code, out.getvalue(), err.getvalue()

    def test_each_encoding_fault_fails_structure_and_does_not_crash(self):
        cases = {
            "bom.yaml": b"\xef\xbb\xbf" + CLEAN,
            "crlf.yaml": CLEAN.replace(b"\n", b"\r\n"),
            "lone-cr.yaml": CLEAN.replace(b"nginx\n", b"nginx\r"),
            "no-newline.yaml": CLEAN[:-1],
            "invalid.yaml": CLEAN.replace(b"nginx", b"\xc3\x28"),
        }
        for name, data in cases.items():
            with self.subTest(file=name):
                code, out, err = self.check(name, data)
                self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
                self.assertIn("CMP-STRUCT-004", out)
                self.assertEqual(err, "")

    def test_a_path_outside_the_root_is_exit_two(self):
        code, out, err = self.check("../escape.yaml", CLEAN)
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertEqual(out, "")
        self.assertIn("outside the root", err)
