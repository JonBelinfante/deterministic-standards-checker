# python-kind: test
"""The single-file checker (AC15, AC17).

The same bytes come from every build, it runs from any folder with only
the interpreter, and it carries the rule data.
"""

import contextlib
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

from tools import build_zipapp

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"
TIMEOUT = 60
FILES = ("count-lines.md", "project-guide.md")
AS_3_9 = ("import runpy, sys; sys.version_info = (3, 9, 0, 'final', 0); "
          "runpy.run_path(sys.argv[1], run_name='__main__')")


class TheSingleFile(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.out = Path(self._folder.name)

    def tearDown(self):
        self._folder.cleanup()

    def test_two_builds_give_the_same_bytes(self):
        first = build_zipapp.build(self.out / "one")
        second = build_zipapp.build(self.out / "two")
        self.assertEqual(first, second)
        self.assertEqual((self.out / "one" / "markdowncheck.pyz").read_bytes(),
                         (self.out / "two" / "markdowncheck.pyz").read_bytes())

    def test_the_checksum_file_matches_the_bytes(self):
        digest = build_zipapp.build(self.out)
        data = (self.out / "markdowncheck.pyz").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual(
            (self.out / "markdowncheck.pyz.sha256").read_text(
                encoding="utf-8"),
            f"{digest}  markdowncheck.pyz\n")

    def test_it_carries_the_package_and_its_data_and_nothing_else(self):
        build_zipapp.build(self.out)
        with zipfile.ZipFile(self.out / "markdowncheck.pyz") as archive:
            names = set(archive.namelist())
        self.assertIn("__main__.py", names)
        self.assertIn("markdowncheck/data/rules.json", names)
        self.assertIn("markdowncheck/syntax/parse.py", names)
        for name in names:
            self.assertTrue(name == "__main__.py"
                            or name.startswith("markdowncheck/"), name)
            self.assertNotIn("__pycache__", name)

    def test_it_runs_from_another_folder_with_only_the_interpreter(self):
        build_zipapp.build(self.out)
        run = subprocess.run(
            [sys.executable, "-I", str(self.out / "markdowncheck.pyz"),
             "check", "--root", str(COMFORT), *FILES],
            cwd=self.out, capture_output=True, text=True, check=False,
            timeout=TIMEOUT)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("conforms", run.stdout)

    def test_an_older_interpreter_gets_no_verdict_and_exit_3(self):
        build_zipapp.build(self.out)
        run = subprocess.run(
            [sys.executable, "-I", "-c", AS_3_9,
             str(self.out / "markdowncheck.pyz")],
            cwd=self.out, capture_output=True, text=True, check=False,
            timeout=TIMEOUT)
        self.assertEqual(run.returncode, 3, run.stdout + run.stderr)
        self.assertEqual(run.stdout, "")
        self.assertEqual(
            run.stderr,
            "markdowncheck: Python 3.12 or later is needed, this is 3.9: "
            "no verdict\n")

    def test_the_command_line_builds_where_it_is_told(self):
        with (mock.patch.object(sys, "argv", ["build", str(self.out)]),
              contextlib.redirect_stdout(io.StringIO()) as printed):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertEqual(len(printed.getvalue().strip()), 64)
        self.assertTrue((self.out / "markdowncheck.pyz").exists())

    def test_the_command_line_builds_into_dist_by_default(self):
        with (mock.patch.object(sys, "argv", ["build"]),
              mock.patch.object(build_zipapp, "ROOT", self.out),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertTrue((self.out / "dist" / "markdowncheck.pyz").exists())


if __name__ == "__main__":
    unittest.main()
