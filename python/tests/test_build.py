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
FILES = ("inventory.py", "line_report.py", "test_text_stats.py",
         "text_stats.py")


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
        self.assertEqual((self.out / "one" / "pythoncheck.pyz").read_bytes(),
                         (self.out / "two" / "pythoncheck.pyz").read_bytes())

    def test_the_checksum_file_matches_the_bytes(self):
        digest = build_zipapp.build(self.out)
        data = (self.out / "pythoncheck.pyz").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual(
            (self.out / "pythoncheck.pyz.sha256").read_text(encoding="utf-8"),
            f"{digest}  pythoncheck.pyz\n")

    def test_it_carries_the_package_and_its_data_and_nothing_else(self):
        build_zipapp.build(self.out)
        with zipfile.ZipFile(self.out / "pythoncheck.pyz") as archive:
            names = set(archive.namelist())
        self.assertIn("__main__.py", names)
        self.assertIn("pythoncheck/data/rules.json", names)
        self.assertIn("pythoncheck/syntax/parse.py", names)
        for name in names:
            self.assertTrue(name == "__main__.py"
                            or name.startswith("pythoncheck/"), name)
            self.assertNotIn("__pycache__", name)

    def test_it_runs_from_another_folder_with_only_the_interpreter(self):
        build_zipapp.build(self.out)
        run = subprocess.run(
            [sys.executable, "-I", str(self.out / "pythoncheck.pyz"),
             "check", "--root", str(COMFORT), *FILES],
            cwd=self.out, capture_output=True, text=True, check=False,
            timeout=TIMEOUT)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("conforms", run.stdout)

    def test_the_command_line_builds_where_it_is_told(self):
        with (mock.patch.object(sys, "argv", ["build", str(self.out)]),
              contextlib.redirect_stdout(io.StringIO()) as printed):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertEqual(len(printed.getvalue().strip()), 64)
        self.assertTrue((self.out / "pythoncheck.pyz").exists())

    def test_the_command_line_builds_into_dist_by_default(self):
        with (mock.patch.object(sys, "argv", ["build"]),
              mock.patch.object(build_zipapp, "ROOT", self.out),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertTrue((self.out / "dist" / "pythoncheck.pyz").exists())
