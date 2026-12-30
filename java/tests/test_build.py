# python-kind: test
"""The single-file checker (AC15, AC17).

The same bytes come from every build, it runs from any folder with only
the interpreter and no Java installation, and it carries the rule data.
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
TIMEOUT = 120
AS_3_9 = ("import runpy, sys; sys.version_info = (3, 9, 0, 'final', 0); "
          "runpy.run_path(sys.argv[1], run_name='__main__')")


def comfort_names() -> list[str]:
    """List the reference files, relative to the comfort folder.

    Returns:
        The names, by name.
    """
    return sorted(path.relative_to(COMFORT).as_posix()
                  for path in COMFORT.rglob("*.java"))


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
        self.assertEqual((self.out / "one" / "javacheck.pyz").read_bytes(),
                         (self.out / "two" / "javacheck.pyz").read_bytes())

    def test_the_checksum_file_matches_the_bytes(self):
        digest = build_zipapp.build(self.out)
        data = (self.out / "javacheck.pyz").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual(
            (self.out / "javacheck.pyz.sha256").read_text(encoding="utf-8"),
            f"{digest}  javacheck.pyz\n")

    def test_it_carries_the_package_and_its_data_and_nothing_else(self):
        build_zipapp.build(self.out)
        with zipfile.ZipFile(self.out / "javacheck.pyz") as archive:
            names = set(archive.namelist())
        self.assertIn("__main__.py", names)
        self.assertIn("javacheck/data/rules.json", names)
        self.assertIn("javacheck/syntax/decode.py", names)
        for name in names:
            self.assertTrue(name == "__main__.py"
                            or name.startswith("javacheck/"), name)
            self.assertNotIn("__pycache__", name)

    def test_the_entries_have_fixed_times_and_modes(self):
        build_zipapp.build(self.out)
        with zipfile.ZipFile(self.out / "javacheck.pyz") as archive:
            for info in archive.infolist():
                self.assertEqual(info.date_time, build_zipapp.EPOCH)
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)

    def test_it_runs_from_another_folder_with_only_the_interpreter(self):
        build_zipapp.build(self.out)
        names = comfort_names()
        self.assertTrue(names)
        run = subprocess.run(
            [sys.executable, "-I", str(self.out / "javacheck.pyz"),
             "check", "--root", str(COMFORT), *names],
            cwd=self.out, env={"PATH": ""}, capture_output=True, text=True,
            check=False, timeout=TIMEOUT)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(run.stdout.count("conforms to"), len(names))

    def test_it_writes_the_trail_when_asked_and_the_same_as_the_package(self):
        build_zipapp.build(self.out)
        names = comfort_names()
        trails = {}
        for label, command, cwd in (
            ("file", [str(self.out / "javacheck.pyz")], self.out),
            ("package", ["-m", "javacheck"], ROOT),
        ):
            target = self.out / f"{label}.trail"
            run = subprocess.run(
                [sys.executable, "-I" if label == "file" else "-B", *command,
                 "check", "--root", str(COMFORT), "--trail", str(target),
                 *names],
                cwd=cwd, env={"PATH": "", "PYTHONPATH": str(ROOT)},
                capture_output=True, text=True, check=False, timeout=TIMEOUT)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            trails[label] = target.read_bytes()
        self.assertEqual(trails["file"], trails["package"])
        self.assertEqual(trails["file"].count(b"\n"), 2 + 136 * len(names))

    def test_an_older_interpreter_gets_no_verdict_and_exit_3(self):
        build_zipapp.build(self.out)
        run = subprocess.run(
            [sys.executable, "-I", "-c", AS_3_9,
             str(self.out / "javacheck.pyz")],
            cwd=self.out, capture_output=True, text=True, check=False,
            timeout=TIMEOUT)
        self.assertEqual(run.returncode, 3, run.stdout + run.stderr)
        self.assertEqual(run.stdout, "")
        self.assertEqual(
            run.stderr,
            "javacheck: Python 3.12 or later is needed, this is 3.9: "
            "no verdict\n")

    def test_the_command_line_builds_where_it_is_told(self):
        with (mock.patch.object(sys, "argv", ["build", str(self.out)]),
              contextlib.redirect_stdout(io.StringIO()) as printed):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertEqual(len(printed.getvalue().strip()), 64)
        self.assertTrue((self.out / "javacheck.pyz").exists())

    def test_the_command_line_builds_into_dist_by_default(self):
        with (mock.patch.object(sys, "argv", ["build"]),
              mock.patch.object(build_zipapp, "ROOT", self.out),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(build_zipapp.main(), 0)
        self.assertTrue((self.out / "dist" / "javacheck.pyz").exists())
