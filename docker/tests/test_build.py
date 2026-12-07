# python-kind: test
"""The single-file deliverable (P9-1; PRD AC15, AC17).

It is the same bytes on every build, it runs from any folder with only
the interpreter (python3 -I), and it carries the rule data.
"""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools import build_zipapp

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"


class TheSingleFile(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_two_builds_give_the_same_bytes(self):
        first = build_zipapp.build(str(self.out / "one"))
        second = build_zipapp.build(str(self.out / "two"))
        self.assertEqual(first, second)
        self.assertEqual(
            (self.out / "one" / "dockerfilecheck.pyz").read_bytes(),
            (self.out / "two" / "dockerfilecheck.pyz").read_bytes(),
        )

    def test_the_checksum_file_matches_the_bytes(self):
        digest = build_zipapp.build(str(self.out))
        data = (self.out / "dockerfilecheck.pyz").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual(
            (self.out / "dockerfilecheck.pyz.sha256").read_text(
                encoding="utf-8"
            ),
            f"{digest}  dockerfilecheck.pyz\n",
        )

    def test_it_carries_the_packaged_data_and_the_notice(self):
        build_zipapp.build(str(self.out))
        with zipfile.ZipFile(self.out / "dockerfilecheck.pyz") as archive:
            names = set(archive.namelist())
        self.assertIn("__main__.py", names)
        self.assertIn("dockerfilecheck/data/rules.json", names)
        self.assertIn("dockerfilecheck/parser/parser.py", names)
        self.assertFalse(any("tests" in name for name in names))

    def test_it_runs_from_another_folder_with_only_the_interpreter(self):
        build_zipapp.build(str(self.out))
        run = subprocess.run(
            [
                sys.executable,
                "-I",
                str(self.out / "dockerfilecheck.pyz"),
                "check",
                "--root",
                str(COMFORT),
                "small.Dockerfile",
                "medium.Dockerfile",
                "large.Dockerfile",
                "bash-runner.Dockerfile",
            ],
            cwd=self._dir.name,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("conforms", run.stdout)
