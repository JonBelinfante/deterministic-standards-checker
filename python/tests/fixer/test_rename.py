# python-kind: test
import ast
import json
from unittest import mock

from tests.fixer.helpers import InFolder
from tools.fixer import common, pyfix, rename

SOURCE = """\
def f(a, other):
    for b in a:
        _ = b
    try:
        c = other
    except KeyError as e:
        return e, c
"""


class TheNames(InFolder):
    """Tests of the names."""

    def test_each_one_letter_name_is_listed_by_function(self):
        self.put("a.py", SOURCE)
        self.put("b.py", "value = 1\n")
        code, out, _ = self.call(pyfix.main, "names", "a.py", "b.py")
        self.assertEqual(code, 0)
        self.assertEqual(
            out.split("\n")[:3],
            ["a.py", "  f a: def f(a, other):", "  f b: for b in a:"])
        self.assertNotIn("b.py", out)

    def test_names_arguments_and_handlers_are_renamed(self):
        self.put("a.py", SOURCE)
        wanted = {"a.py": {"f": {"a": "items", "b": "item", "e": "error",
                                 "c": "copy"}}}
        self.put("map.json", json.dumps(wanted))
        code, out, _ = self.call(pyfix.main, "rename", "map.json")
        self.assertEqual((code, out), (0, "1 of 1 files changed or kept\n"))
        self.assertIn("except KeyError as error:", self.got("a.py"))
        self.assertIn("for item in items:", self.got("a.py"))

    def test_renames_that_would_collide_are_skipped(self):
        for mapping, label in (
            ({"a": "other"}, "f"),
            ({"a": "for"}, "f"),
            ({"a": "9x"}, "f"),
            ({"a": "same", "b": "same"}, "f"),
            ({"a": "new"}, "missing"),
        ):
            with self.subTest(mapping=mapping, label=label):
                skipped = rename.rename_text("a.py", SOURCE,
                                             {label: mapping})[1]
                self.assertIn("SKIPPED a.py: cannot rename", skipped[0])

    def test_a_skipped_name_is_printed(self):
        self.put("a.py", SOURCE)
        self.put("map.json", json.dumps({"a.py": {"f": {"a": "other"}}}))
        out = self.call(pyfix.main, "rename", "map.json")[1]
        self.assertIn("SKIPPED a.py", out)

    def test_a_result_that_differs_is_refused(self):
        with mock.patch.object(rename, "_edit_lines", return_value="x = 1\n"):
            new = rename.rename_text("a.py", SOURCE, {"f": {"a": "items"}})[0]
        self.assertIsNone(new)

    def test_a_name_that_is_not_where_the_tree_says_is_an_error(self):
        edits = {(1, 0, "a", "b")}
        with self.assertRaisesRegex(common.FixerError, "not where"):
            rename._edit_lines("x = 1\n", edits)

    def test_a_node_that_cannot_be_renamed_is_an_error(self):
        scope = ast.parse("import os as o\n")
        with (
            mock.patch.object(common, "bound_name", return_value="o"),
            self.assertRaisesRegex(common.FixerError, "cannot rename"),
        ):
            rename._rename_tree(scope, {"o": "other"})

    def test_a_missing_black_is_reported_without_a_traceback(self):
        self.put("a.py", "x = 1\n")
        with mock.patch.object(common.shutil, "which", return_value=None):
            code, _, err = self.call(pyfix.main, "fix", "a.py")
        self.assertEqual(code, 1)
        self.assertIn("pyfix: black is not on PATH", err)
