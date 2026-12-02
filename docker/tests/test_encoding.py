# python-kind: test
"""Line endings, encodings and paths at the command line (P8-3).

See PRD AC4. The golden samples judge each rule. These tests check the
whole run: nothing crashes on bad bytes, the byte rule reports them, and
an outside-root path is exit 2.
"""
import io
import tempfile
import unittest
from pathlib import Path

from dockerfilecheck import cli
from dockerfilecheck.exits import EXIT_DOES_NOT_CONFORM, EXIT_INPUT_ERROR

CLEAN = b"FROM python:3.12.4-slim-bookworm\nUSER app\n"


class TheEncodingCases(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def check(self, name, data):
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            ["check", "--root", str(self.root), name], out=out, err=err
        )
        return code, out.getvalue(), err.getvalue()

    def test_each_encoding_fault_fails_structure_and_does_not_crash(self):
        cases = {
            "bom.Dockerfile": b"\xef\xbb\xbf" + CLEAN,
            "crlf.Dockerfile": CLEAN.replace(b"\n", b"\r\n"),
            "lone-cr.Dockerfile": CLEAN.replace(b"\n", b"\r"),
            "no-newline.Dockerfile": CLEAN[:-1],
            "invalid.Dockerfile": CLEAN.replace(b"app", b"\xc3\x28"),
            "latin-1.Dockerfile": CLEAN + b"# caf\xe9\n",
        }
        for name, data in cases.items():
            with self.subTest(file=name):
                code, out, err = self.check(name, data)
                self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
                self.assertIn("DKF-STRUCT-002", out)
                self.assertEqual(err, "")

    def test_a_crlf_file_is_still_judged_by_the_other_rules(self):
        code, out, _ = self.check(
            "crlf.Dockerfile", b"FROM python\r\nUSER app\r\n"
        )
        self.assertIn("DKF-STRUCT-002", out)
        self.assertIn("DKF-BASE-001", out)

    def test_an_empty_file_conforms_to_the_byte_rule_and_has_nothing_to_judge(
        self
    ):
        code, out, _ = self.check("empty.Dockerfile", b"")
        self.assertEqual(code, 0)

    def test_binary_input_gives_a_verdict_not_a_traceback(self):
        code, out, err = self.check("binary.Dockerfile", bytes(range(256)) * 4)
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertEqual(err, "")
        self.assertIn("DKF-STRUCT-001", out)

    def test_a_path_outside_the_root_is_exit_two(self):
        code, out, err = self.check("../escape.Dockerfile", CLEAN)
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertEqual(out, "")
        self.assertIn("outside the root", err)

    def test_paths_are_reported_relative_to_the_root_with_slashes(self):
        code, out, _ = self.check(
            "services/api/Dockerfile", CLEAN.replace(b"app", b"root")
        )
        self.assertIn("services/api/Dockerfile:2:1", out)
        self.assertNotIn(str(self.root), out)

    def test_a_non_ascii_path_is_read_and_reported(self):
        code, out, _ = self.check(
            "café/Dockerfile", CLEAN.replace(b"app", b"root")
        )
        self.assertIn("café/Dockerfile:2:1", out)


if __name__ == "__main__":
    unittest.main()
