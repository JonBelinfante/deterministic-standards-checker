# python-kind: test
"""The checker meets its own standard, as far as the record says (C-11, AC14).

The baseline is a ratchet. A file may not get a finding that the record does
not hold, and a finding that is fixed must be taken out of the record, so the
record only shrinks. The delivery plan empties it at task A-6.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import own_standard


class TheRatchet(unittest.TestCase):
    def test_the_findings_are_the_recorded_ones(self):
        recorded = json.loads(
            own_standard.BASELINE.read_text(encoding="utf-8")
        )
        self.assertEqual(own_standard.findings(), recorded)

    def test_the_record_is_in_its_fixed_layout(self):
        text = own_standard.BASELINE.read_text(encoding="utf-8")
        data = json.loads(text)
        self.assertEqual(text, json.dumps(data, indent=2, sort_keys=True)
                         + "\n")

    def test_the_record_names_files_that_exist(self):
        recorded = json.loads(
            own_standard.BASELINE.read_text(encoding="utf-8")
        )
        for path in recorded:
            with self.subTest(path=path):
                self.assertTrue((own_standard.ROOT / path).exists())


class TheRecording(unittest.TestCase):
    def test_recording_writes_the_findings_in_the_fixed_layout(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "baseline.json"
            with mock.patch.object(own_standard, "BASELINE", path):
                own_standard.record()
            text = path.read_text(encoding="utf-8")
        self.assertEqual(json.loads(text), own_standard.findings())
        self.assertTrue(text.endswith("\n"))


class TheFiles(unittest.TestCase):
    def test_the_code_of_the_checker_its_tools_and_its_tests_are_judged(self):
        paths = own_standard.judged()
        for expected in ("pythoncheck/cli.py", "pythoncheck/rules/base.py",
                         "tools/make_clauses.py",
                         "tests/test_own_standard.py"):
            self.assertIn(expected, paths)

    def test_the_fixtures_and_the_cache_are_not_judged(self):
        for path in own_standard.judged():
            self.assertNotIn("testdata", path)
            self.assertNotIn("__pycache__", path)

    def test_a_folder_with_a_cache_is_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("pythoncheck/a.py", "pythoncheck/__pycache__/b.py",
                         "tools/c.py", "tests/d.py"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x = 1\n", encoding="utf-8")
            self.assertEqual(own_standard.judged(root),
                             ["pythoncheck/a.py", "tools/c.py", "tests/d.py"])


if __name__ == "__main__":
    unittest.main()
