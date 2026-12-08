# python-kind: test
import ast
import subprocess
import unittest
from unittest import mock

from tests.fixer.helpers import InFolder, need_black
from tools.fixer import common


def _finished(code, out="", err=""):
    return subprocess.CompletedProcess([], code, out, err)


class TheBlack(unittest.TestCase):
    def test_it_formats(self):
        need_black(self)
        self.assertEqual(common.run_black("x=1\n"), "x = 1\n")

    def test_a_missing_black_is_an_error(self):
        with (
            mock.patch.object(common.shutil, "which", return_value=None),
            self.assertRaisesRegex(common.FixerError, "not on PATH"),
        ):
            common.run_black("x = 1\n")

    def test_a_failing_black_is_an_error(self):
        with (
            mock.patch.object(common.shutil, "which", return_value="black"),
            mock.patch.object(common, "run",
                              return_value=_finished(1, err="bad")),
            self.assertRaisesRegex(common.FixerError, "bad"),
        ):
            common.run_black("x = 1\n")


class TheHelperThatNeedsBlack(unittest.TestCase):
    def _run_without(self, environment):
        with (
            mock.patch("shutil.which", return_value=None),
            mock.patch.dict("os.environ", environment, clear=True),
        ):
            need_black(self)

    def test_it_skips_on_a_developer_machine(self):
        with self.assertRaises(unittest.SkipTest):
            self._run_without({})

    def test_it_fails_in_ci(self):
        with self.assertRaisesRegex(AssertionError, "CI must install"):
            self._run_without({"CI": "true"})


class TheTree(InFolder):
    """Tests of the tree."""

    def test_relative_imports_are_named_from_the_package_root(self):
        path = self.put("python/pkg/sub/mod.py", "")
        self.assertEqual(common.absolute_module(path, 1, "a"), "pkg.sub.a")
        self.assertEqual(common.absolute_module(path, 2, None), "pkg")

    def test_a_file_under_no_root_is_refused(self):
        with self.assertRaisesRegex(common.FixerError, "under none of"):
            common.absolute_module(self.put("mod.py", ""), 1, "a")

    def test_the_shape_ignores_layout_and_how_an_import_is_written(self):
        path = "python/pkg/mod.py"
        one = common.shape(path, '"""x   y."""\nfrom .a import b\n')
        two = common.shape(path, '"""x y."""\nfrom pkg.a import (b)\n')
        self.assertEqual(one, two)

    def test_docstrings_are_found_only_where_there_is_one(self):
        tree = ast.parse(
            "\"\"\"M.\"\"\"\n\ndef f():\n    f()\n\ndef g():\n    1\n\n"
            "class C:\n    x = 1\n")
        self.assertEqual(
            [node.value for node in common.docstring_nodes(tree)], ["M."])

    def test_an_empty_module_has_no_docstring(self):
        self.assertEqual(list(common.docstring_nodes(ast.parse(""))), [])

    def test_scopes_stop_at_definitions_in_the_module(self):
        tree = ast.parse(
            "a = 1\nif a:\n    pass\nclass C:\n    def m(self):\n        b\n")
        found = dict(common.scopes(tree))
        self.assertEqual(sorted(found), ["<module>", "C.m"])
        names = {common.bound_name(node)
                 for node in common.walk_scope(found["<module>"])}
        self.assertEqual(names, {None, "a"})
        inside = {common.bound_name(node)
                  for node in common.walk_scope(found["C.m"])}
        self.assertEqual(inside, {None, "self", "b"})

    def test_the_words_of_comments_leave_out_the_kind_line(self):
        self.assertEqual(
            common.comment_words("# python-kind: test\nx = 1  # one two\n"),
            ["one", "two"])
