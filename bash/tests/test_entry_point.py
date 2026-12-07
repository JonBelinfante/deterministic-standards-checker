# python-kind: test
"""Test the command line through `python3 -m bashcheck`.

The command line through `python3 -m bashcheck` (bashcheck/__main__.py),
run in this process.

Other tests start the checker in a child process, which the coverage
trace does not follow (the coverage tool, covtrace). This one runs the
same entry point in-process, so the lines of __main__.py are counted,
and it checks the exit status and the verdict.
"""
import contextlib
import io
from pathlib import Path
import runpy
import sys
import unittest

from tests.helpers import TESTDATA

COMFORT = str(Path(TESTDATA, "comfort"))
HELLO = str(Path(COMFORT, "hello.sh"))


class ThePythonDashMEntry(unittest.TestCase):
    def _run_entry(self, *arguments: str):
        out = io.StringIO()
        saved = sys.argv
        sys.argv = ["bashcheck", *arguments]
        try:
            with (
                contextlib.redirect_stdout(out),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                runpy.run_module("bashcheck.__main__", run_name="__main__")
        finally:
            sys.argv = saved
        return caught.exception.code, out.getvalue()

    def test_a_conforming_script_exits_zero_with_its_verdict(self):
        code, text = self._run_entry("check", "--root", COMFORT, HELLO)
        self.assertEqual(code, 0)
        self.assertIn("conforms to the Bash standard", text)

    def test_no_file_is_a_usage_error(self):
        code, _ = self._run_entry("check", "--root", COMFORT)
        self.assertEqual(code, 2)
