# python-kind: test
"""Tests for the tools in this folder.

Run them from the repository root:
python3 -B -m unittest tools.test_tools
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import edit_text
from tools import t as test_runner
from tools.agent_tools import events


def load_tests(
    loader: unittest.TestLoader, tests: unittest.TestSuite, pattern: str
) -> unittest.TestSuite:
    """Turn the event log off, because the tools write to it.

    Args:
        loader: The loader that found this module.
        tests: The tests of this module.
        pattern: The pattern of the file names being loaded.

    Returns:
        The tests of this module.
    """
    os.environ[events.OFF] = "1"
    return tests

ENCODING = "utf-8"


class TheEdit(unittest.TestCase):
    def test_one_replacement(self):
        self.assertEqual(edit_text.apply("a b c", [["b", "X"]]),
                         ("a X c", 1))

    def test_missing_ambiguous_and_empty_are_refused(self):
        cases = (("a", ["z", "y"]), ("aa", ["a", "b"]), ("a", ["", "b"]))
        for text, pair in cases:
            with self.assertRaises(edit_text.RefusedError):
                edit_text.apply(text, [pair])

    def test_all_replaces_every_occurrence(self):
        found = edit_text.apply("aa", [["a", "b"]], replace_all=True)
        self.assertEqual(found, ("bb", 2))

    def test_a_batch_is_all_or_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.txt"
            path.write_text("one two", encoding=ENCODING)
            pairs = Path(folder) / "p.json"
            pairs.write_text('[["one", "1"], ["missing", "x"]]',
                             encoding=ENCODING)
            code = edit_text.main([str(path), "--json", str(pairs)])
            self.assertEqual(code, 1)
            self.assertEqual(path.read_text(encoding=ENCODING), "one two")
            self.assertEqual(edit_text.main([str(path), "two", "2"]), 0)
            self.assertEqual(path.read_text(encoding=ENCODING), "one 2")

    def test_a_missing_file_is_refused(self):
        self.assertEqual(edit_text.main(["/no/such/file", "a", "b"]), 1)

    def test_pairs_can_come_from_standard_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "f.txt"
            path.write_text("one", encoding=ENCODING)
            with (
                mock.patch.object(edit_text.sys, "stdin", new=mock.Mock()),
                mock.patch.object(edit_text.json, "load",
                                  return_value=[["one", "1"]]),
            ):
                code = edit_text.main([str(path), "--json", "-"])
            self.assertEqual(code, 0)
            self.assertEqual(path.read_text(encoding=ENCODING), "1")


class TheTestSummary(unittest.TestCase):
    RULE = "=" * 70
    DASHES = "-" * 70
    OUTPUT = (
        f"F\n{RULE}\nFAIL: test_x (tests.test_a.A)\n{DASHES}\n"
        'Traceback (most recent call last):\n  File "x.py", line 1\n'
        f"AssertionError: 1 != 2\n\n{DASHES}\nRan 5 tests in 0.1s\n\n"
        "FAILED (failures=1)\n"
    )

    def test_only_the_failures_and_the_summary_are_kept(self):
        self.assertEqual(
            test_runner.summarise(self.OUTPUT),
            ["FAIL: test_x (tests.test_a.A)", "    AssertionError: 1 != 2",
             "Ran 5 tests in 0.1s", "FAILED (failures=1)"])

    def test_a_pass_is_two_lines(self):
        self.assertEqual(
            test_runner.summarise("Ran 3 tests in 0.0s\n\nOK\n"),
            ["Ran 3 tests in 0.0s", "OK"])

    def test_usage_errors(self):
        self.assertEqual(test_runner.main([]), 2)
        self.assertEqual(test_runner.main(["cobol"]), 2)
        self.assertEqual(test_runner.main(["bash", "--coverage"]), 2)

    def test_the_python_flavour_uses_its_own_interpreter(self):
        self.assertEqual(test_runner.FLAVOURS["python"], "python")
        self.assertEqual(test_runner.INTERPRETERS,
                         {"java": "python3.12", "markdown": "python3.12",
                          "python": "python3.12"})
        self.assertEqual(test_runner.run("python", coverage=False), 0)
