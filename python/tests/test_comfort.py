# python-kind: test
"""The comfort files (A-1, A-8; PRD AC13): they pass every rule.

The verdict on them is also recorded in `expected.json` and compared on
every run, so a change of output shows as a change of this file.
"""

import io
import json
from pathlib import Path
import unittest

from pythoncheck import cli

COMFORT = Path(__file__).resolve().parent.parent / "testdata" / "comfort"
FILES = ["inventory.py", "line_report.py", "test_text_stats.py",
         "text_stats.py"]


def _run(*options: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(["check", "--root", str(COMFORT), *options, *FILES],
                    out=out, err=err)
    return code, out.getvalue(), err.getvalue()


class TheComfortFiles(unittest.TestCase):
    def test_the_folder_holds_exactly_the_listed_files(self):
        found = sorted(path.name for path in COMFORT.glob("*.py"))
        self.assertEqual(found, FILES)

    def test_every_file_passes_every_rule(self):
        code, out, err = _run("--format", "json")
        self.assertEqual(code, 0, out + err)
        verdict = json.loads(out)
        self.assertEqual(verdict["result"], "conforms")
        self.assertEqual(verdict["header"]["rulesChecked"], 189)

    def test_the_text_verdict_says_conforms_for_each_file(self):
        code, out, _ = _run()
        self.assertEqual(code, 0)
        for name in FILES:
            self.assertIn(f"{name}: conforms to the Python standard", out)

    def test_the_verdict_is_the_recorded_snapshot(self):
        out = _run("--format", "json")[1]
        recorded = (COMFORT / "expected.json").read_text(encoding="utf-8")
        self.assertEqual(out, recorded)

    def test_the_same_run_gives_the_same_bytes(self):
        self.assertEqual(_run("--format", "json"), _run("--format", "json"))
