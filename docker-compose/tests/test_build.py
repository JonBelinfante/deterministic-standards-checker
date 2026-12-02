# python-kind: test
"""The single-file deliverable (P10 B-1, B-3; PRD AC15, AC17).

The same bytes come from every build, it runs from any folder with only
the interpreter (python3 -I), and it carries the schema notice.
"""

from __future__ import annotations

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
TIMEOUT = 120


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
        self.assertEqual((self.out / "one" / "composecheck.pyz").read_bytes(),
                         (self.out / "two" / "composecheck.pyz").read_bytes())

    def test_the_checksum_file_matches_the_bytes(self):
        digest = build_zipapp.build(str(self.out))
        data = (self.out / "composecheck.pyz").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual((self.out / "composecheck.pyz.sha256").read_text(
            encoding="utf-8"
        ),
                         f"{digest}  composecheck.pyz\n")

    def test_it_carries_the_packaged_data_and_the_notice(self):
        build_zipapp.build(str(self.out))
        with zipfile.ZipFile(self.out / "composecheck.pyz") as archive:
            names = set(archive.namelist())
        self.assertIn("__main__.py", names)
        self.assertIn("composecheck/data/compose-spec.json", names)
        self.assertIn("composecheck/data/rules.json", names)
        self.assertIn("composecheck/data/NOTICE.txt", names)
        self.assertIn("composecheck/data/LICENSE-2.0.txt", names)
        self.assertFalse(any("tests" in name for name in names))

    def test_it_runs_from_another_folder_with_only_the_interpreter(self):
        build_zipapp.build(str(self.out))
        run = subprocess.run(
            [
                sys.executable,
                "-I",
                str(self.out / "composecheck.pyz"),
                "check",
                "--root",
                str(COMFORT),
             "--env-file",
             ".env.example",
             "small.yaml",
             "medium.yaml",
             "large.yaml",
             "compose.override.yaml", "compose.prod.yaml"],
            cwd=self._dir.name, capture_output=True, text=True,
            check=False,
            timeout=TIMEOUT,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("conforms", run.stdout)
