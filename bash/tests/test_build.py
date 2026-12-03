# python-kind: test
"""Test the single-file deliverable (G5; PRD AC15, AC17).

The single-file deliverable is reproducible and behaves like the source
tree (G5; PRD AC15, AC17).
"""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools import build_zipapp

ROOT = build_zipapp.ROOT
COMFORT = str(Path(ROOT, "testdata", "comfort"))


class ZipappTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.one, cls.two = (
            tempfile.TemporaryDirectory(),
            tempfile.TemporaryDirectory(),
        )
        cls.digest_one = build_zipapp.build(cls.one.name)
        cls.digest_two = build_zipapp.build(cls.two.name)
        cls.path = str(Path(cls.one.name, "bashcheck.pyz"))

    @classmethod
    def tearDownClass(cls):
        cls.one.cleanup()
        cls.two.cleanup()

    def test_two_builds_are_identical_bytes(self):
        self.assertEqual(self.digest_one, self.digest_two)
        with (
            open(self.path, "rb") as handle,
            open(str(Path(self.two.name, "bashcheck.pyz")), "rb") as second,
        ):
            self.assertEqual(handle.read(), second.read())

    def test_checksum_file_matches(self):
        with open(self.path, "rb") as handle:
            digest = hashlib.sha256(handle.read()).hexdigest()
        with open(self.path + ".sha256", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), f"{digest}  bashcheck.pyz\n")

    def test_contents_are_sorted_dated_and_free_of_caches(self):
        with zipfile.ZipFile(self.path) as archive:
            names = [info.filename for info in archive.infolist()]
            self.assertEqual(names, sorted(names))
            self.assertIn("bashcheck/data/rules.json", names)
            self.assertFalse(
                [
                    name
                    for name in names
                    if "__pycache__" in name or name.endswith(".pyc")
                ]
            )
            self.assertEqual(
                {info.date_time for info in archive.infolist()},
                {(1980, 1, 1, 0, 0, 0)},
            )
            self.assertEqual(
                {info.compress_type for info in archive.infolist()},
                {zipfile.ZIP_STORED},
            )

    def test_first_line_is_fixed(self):
        with open(self.path, "rb") as handle:
            self.assertEqual(handle.readline(), b"#!/usr/bin/env python3\n")

    def test_file_gives_the_same_output_as_the_source_tree(self):
        scripts = sorted(
            str(Path(COMFORT, name))
            for name in os.listdir(COMFORT)
            if name.endswith(".sh")
        )
        args = ["check", "--root", COMFORT] + scripts
        packed = subprocess.run(
            [sys.executable, "-B", self.path] + args,
            capture_output=True,
            cwd=tempfile.gettempdir(),
            check=False,
            timeout=600,
        )
        source = subprocess.run(
            [sys.executable, "-B", "-m", "bashcheck"] + args,
            capture_output=True,
            cwd=ROOT,
            check=False,
            timeout=600,
        )
        self.assertEqual(
            (packed.returncode, packed.stdout, packed.stderr),
            (source.returncode, source.stdout, source.stderr),
        )
        self.assertEqual(packed.returncode, 0, packed.stdout.decode())
