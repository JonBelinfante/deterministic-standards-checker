# python-kind: test
"""Determinism (A-3; PRD AC1, AC2): the same input gives the same bytes.

The output is the same on repeat, in any file order, from any working
folder, under any locale or environment, and for any hash seed.
"""

import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pythoncheck import cli

PYTHON_FOLDER = Path(__file__).resolve().parent.parent
CLEAN = b"# python-kind: library\nVALUE = 1\n"
FAULTY = b"# python-kind: library\nVALUE = None\nOTHER = VALUE == None\n"
BROKEN = b"# python-kind: library\ndef (:\n"
NAMES = ["a.py", "b.py", "c.py"]
SEEDS = ("0", "1", "4242")


def _restore(saved: dict[str, str | None]) -> None:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


class WithFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "a.py").write_bytes(CLEAN)
        (self.root / "b.py").write_bytes(FAULTY)
        (self.root / "c.py").write_bytes(BROKEN)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)

    def run_check(self, names, form="json"):
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", str(self.root), "--format", form, *names]
        code = cli.main(argv, out=out, err=err)
        return code, out.getvalue(), err.getvalue()


class TheOutput(WithFolder):
    """Runs through the command line function."""

    def test_repeat_runs_are_byte_identical(self):
        runs = {self.run_check(NAMES) for _ in range(5)}
        self.assertEqual(len(runs), 1)

    def test_the_run_has_findings_so_the_test_means_something(self):
        code, out, _unused = self.run_check(NAMES)
        self.assertEqual(code, 1)
        self.assertIn("PYT-IDIOM-004", out)
        self.assertIn("PYT-STRUCT-001", out)

    def test_file_order_does_not_change_the_verdict(self):
        forward = self.run_check(NAMES)
        self.assertEqual(forward, self.run_check(["c.py", "a.py", "b.py"]))
        self.assertEqual(forward, self.run_check(list(reversed(NAMES))))

    def test_a_file_named_twice_is_judged_once(self):
        self.assertEqual(self.run_check(NAMES),
                         self.run_check([*NAMES, "a.py", "b.py"]))

    def test_the_working_folder_does_not_change_the_verdict(self):
        here = self.run_check(NAMES)
        os.chdir(tempfile.gettempdir())
        self.assertEqual(here, self.run_check(NAMES))

    def test_the_locale_and_environment_do_not_change_the_verdict(self):
        keys = ("LANG", "LC_ALL", "HOME", "PWD", "PYTHONCHECK_TEST")
        saved = {key: os.environ.get(key) for key in keys}
        self.addCleanup(_restore, saved)
        plain = self.run_check(NAMES)
        os.environ.update({"LANG": "de_DE.UTF-8", "LC_ALL": "de_DE.UTF-8",
                           "HOME": "/nowhere", "PWD": "/nowhere",
                           "PYTHONCHECK_TEST": "1"})
        self.assertEqual(plain, self.run_check(NAMES))

    def test_the_text_output_is_stable_too(self):
        self.assertEqual(self.run_check(NAMES, "text"),
                         self.run_check(NAMES, "text"))


class TheProcess(WithFolder):
    """Runs through a process of its own."""

    def _process_output(self, seed: str, form: str) -> bytes:
        env = {"PATH": os.environ.get("PATH", ""),
               "PYTHONPATH": str(PYTHON_FOLDER), "PYTHONHASHSEED": seed,
               "LC_ALL": "C"}
        done = subprocess.run(
            [sys.executable, "-B", "-m", "pythoncheck", "check", "--root",
             str(self.root), "--format", form, *NAMES],
            capture_output=True, env=env, cwd=str(self.root), check=False,
            timeout=120)
        return done.stdout + done.stderr

    def test_the_hash_seed_does_not_change_the_output(self):
        for form in ("json", "text"):
            with self.subTest(form=form):
                outputs = {self._process_output(seed, form) for seed in SEEDS}
                self.assertEqual(len(outputs), 1)

    def test_a_process_gives_what_the_command_line_function_gives(self):
        out = self.run_check(NAMES)[1]
        self.assertEqual(self._process_output("0", "json").decode(), out)
