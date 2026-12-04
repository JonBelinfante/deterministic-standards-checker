# python-kind: test
"""Finding, reading and parsing the files of a survey."""

import ast
import unittest

from survey import files
from survey.tests.helpers import Folder


class TheProfile(unittest.TestCase):
    def test_a_declared_profile_is_used(self):
        profile = files.profile_of("a.py", ("# python-kind: script",))
        self.assertEqual(profile, ("script", True))

    def test_a_declaration_after_a_shebang_counts(self):
        lines = ("#!/usr/bin/env python3", "# python-kind: library")
        self.assertEqual(files.profile_of("a.py", lines), ("library", True))

    def test_a_declaration_on_line_3_does_not_count(self):
        lines = ("", "", "# python-kind: script")
        self.assertEqual(files.profile_of("a.py", lines), ("library", False))

    def test_a_test_is_known_by_its_name(self):
        self.assertEqual(files.profile_of("test_a.py", ()), ("test", False))

    def test_a_test_is_known_by_its_folder(self):
        found = files.profile_of("pkg/tests/helpers.py", ())
        self.assertEqual(found, ("test", False))

    def test_a_script_is_known_by_its_guard(self):
        lines = ("x = 1", 'if __name__ == "__main__":')
        self.assertEqual(files.profile_of("a.py", lines), ("script", False))


class TheParse(unittest.TestCase):
    def test_text_that_is_not_utf8_has_no_tree(self):
        self.assertEqual(files.parse(b"\xff"), (None, ()))

    def test_a_syntax_error_keeps_the_lines(self):
        tree, lines = files.parse(b"def (\n")
        self.assertIsNone(tree)
        self.assertEqual(lines, ("def (", ""))

    def test_crlf_endings_give_the_same_lines(self):
        tree, lines = files.parse(b"x = 1\r\ny = 2\r\n")
        self.assertIsInstance(tree, ast.Module)
        self.assertEqual(lines, ("x = 1", "y = 2", ""))


class TheCodeLines(unittest.TestCase):
    def test_blanks_comments_and_docstrings_are_left_out(self):
        source = '"""Doc\n\nmore."""\n\n# note\nx = 1  # kept\n'
        tree, lines = files.parse(source.encode())
        self.assertEqual(files.code_line_numbers(tree, lines), {6})

    def test_with_no_tree_every_line_with_code_counts(self):
        lines = ("x = (", "# note", "")
        self.assertEqual(files.code_line_numbers(None, lines), {1})


class TheLoad(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)

    def test_a_folder_gives_its_files_sorted_without_caches(self):
        for path in ("pkg/b.py", "pkg/a.py", "pkg/__pycache__/c.py"):
            self.folder.write(path, "x = 1\n")
        found = files.discover(self.folder.root, "pkg")
        self.assertEqual(found, ["pkg/a.py", "pkg/b.py"])

    def test_a_file_gives_itself(self):
        self.folder.write("a.py", "x = 1\n")
        self.assertEqual(files.discover(self.folder.root, "a.py"), ["a.py"])

    def test_a_file_under_both_kinds_of_path_is_measured_once(self):
        self.folder.write("pkg/a.py", "x = 1\n\ny = 2\n")
        modules = self.folder.load(["pkg/a.py"], ["pkg"])
        self.assertEqual(len(modules), 1)
        self.assertTrue(modules[0].measured)
        self.assertEqual(modules[0].group, "pkg/a.py")
        self.assertEqual(modules[0].text_lines, 2)

    def test_context_files_are_not_measured(self):
        self.folder.write("pkg/a.py", "x = 1\n")
        self.folder.write("ctx/b.py", "y = 2\n")
        modules = self.folder.load(["pkg"], ["ctx"])
        found = [(item.path, item.measured) for item in modules]
        self.assertEqual(found, [("ctx/b.py", False), ("pkg/a.py", True)])
