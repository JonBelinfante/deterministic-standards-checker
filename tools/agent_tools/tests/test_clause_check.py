# python-kind: test
"""Tests of clause_check."""

from __future__ import annotations

import contextlib
import io
import runpy
import unittest
from unittest import mock

from tools.agent_tools import clause_check
from tools.agent_tools.tests import fixtures

FILE = "python/tools/clauses/doc_001.py"
DATA = (
    '"""The clauses."""\n\n__all__ = ["CLAUSES"]\n'
    'RULE = "DOC-001"\nCLAUSES = [(RULE, 0, "Says " "so.", "a", "b")]\n'
)


class Case(unittest.TestCase):
    def setUp(self):
        self.repo = fixtures.Repository(self, clause_check)

    def test_data_passes(self):
        self.repo.write(FILE, DATA)
        self.assertEqual(self.repo.call("python")[:2],
                         (0, {"passed": True, "problems": []}))

    def test_anything_that_could_do_something_is_refused(self):
        for text in ("import os", "from os import system", "print(1)",
                     "A = open('x')", "A = f'{B}'", "A = B.c", "A = B[0]",
                     "A = [x for x in B]", "A = 1 + 1", "A.b = 1", "A[0] = 1",
                     "__builtins__ = 1", "def f(): pass", "class C: pass",
                     "if A: pass", "A: int = 1", "B"):
            with self.subTest(text=text):
                self.repo.write(FILE, DATA + text + "\n")
                code, report, _ = self.repo.call("python")
                self.assertEqual(code, 1)
                self.assertEqual(len(report["problems"]), 1)

    def test_a_name_that_reads_as_a_secret_is_refused(self):
        for name in ("PRIVATE_CASE", "API_KEY", "TOKEN"):
            with self.subTest(name=name):
                self.repo.write(FILE, DATA + f'{name} = "a"\n')
                code, report, _ = self.repo.call("python")
                self.assertEqual(code, 1)
                self.assertIn("reads as a secret", report["problems"][0])

    def test_a_name_with_a_checksum_ending_or_no_such_word_passes(self):
        for name in ("KEY_FILE", "PRIVATE_SHA256", "KEYBOARD", "RULE_TWO"):
            with self.subTest(name=name):
                self.repo.write(FILE, DATA + f'{name} = "a"\n')
                self.assertEqual(self.repo.call("python")[0], 0)

    def test_a_file_that_does_not_parse(self):
        self.repo.write(FILE, "A = (")
        self.assertEqual(self.repo.call("python")[1]["problems"],
                         ["doc_001.py: does not parse"])

    def test_every_python_file_in_the_folder_is_checked(self):
        self.repo.write(FILE, DATA)
        self.repo.write("python/tools/clauses/__init__.py", "import os\n")
        self.assertEqual(self.repo.call("python")[1]["problems"], [
            "__init__.py: line 1: only assignments to plain names",
        ])

    def test_a_flavour_with_no_clause_lists(self):
        code, _, err = self.repo.call("python")
        self.assertEqual(code, 2)
        self.assertIn("has no clause lists", err)


class AFolderWithPaths(unittest.TestCase):
    """Java decision 011: a rule folder may hold a paths.json."""

    def test_the_clauses_pass_beside_it(self):
        repo = fixtures.Repository(self, clause_check)
        folder = "java/testdata/golden/JAV-STRUCT-008"
        repo.write(f"{folder}/pass/Order.java", "// java-kind: x\n")
        repo.write(f"{folder}/paths.json", "{}")
        repo.write("java/tools/clauses/struct_008.py", DATA)
        self.assertEqual(repo.call("java")[:2],
                         (0, {"passed": True, "problems": []}))


class AsAProgram(unittest.TestCase):
    def test_it_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["clause_check", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(clause_check.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
