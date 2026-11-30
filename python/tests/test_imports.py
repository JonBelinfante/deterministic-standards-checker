# python-kind: test
"""The import facts (F-3): groups, banned modules and the sort key."""

import ast
import unittest

from pythoncheck import imports

STANDARD = (
    "os", "os.path", "sys", "json", "re", "ast", "typing", "pathlib",
    "collections.abc", "importlib.metadata", "__future__", "unittest.mock",
    "dataclasses", "enum", "functools", "itertools", "hashlib", "tokenize",
    "xml.etree.ElementTree", "concurrent.futures", "email.mime.text",
    "logging.handlers", "tkinter.ttk", "zoneinfo", "tomllib", "sqlite3",
    "_thread", "pickle", "marshal", "shelve", "telnetlib", "ftplib",
)
# Removed in 3.13 but part of the pinned 3.12 list.
REMOVED = ("cgi", "cgitb", "crypt", "nntplib", "pipes", "telnetlib", "uu")
# Removed in 3.12, so not in the pinned list.
GONE = ("imp", "asynchat", "asyncore", "distutils", "smtpd")
# Added after 3.12, so not in the pinned list.
ADDED = ("annotationlib", "compression", "compression.zstd", "_interpreters")
OTHER = (
    "numpy", "requests", "pythoncheck", "pythoncheck.syntax", "yaml",
    "setuptools", "pip", "pkg_resources", "six", "typing_extensions",
    "_pytest", "tests.helpers", "OS", "Json",
)


class TheGroups(unittest.TestCase):
    def test_the_standard_library_is_the_first_group(self):
        for module in STANDARD:
            with self.subTest(module=module):
                self.assertTrue(imports.is_standard(module))
                self.assertEqual(imports.group(module), "standard")

    def test_a_module_removed_after_3_12_is_still_standard(self):
        for module in REMOVED:
            with self.subTest(module=module):
                self.assertEqual(imports.group(module), "standard")

    def test_a_module_added_after_3_12_is_in_the_other_group(self):
        for module in ADDED:
            with self.subTest(module=module):
                self.assertEqual(imports.group(module), "other")

    def test_everything_else_is_the_other_group(self):
        for module in OTHER:
            with self.subTest(module=module):
                self.assertFalse(imports.is_standard(module))
                self.assertEqual(imports.group(module), "other")

    def test_a_module_removed_in_3_12_is_in_the_other_group(self):
        for module in GONE:
            with self.subTest(module=module):
                self.assertEqual(imports.group(module), "other")


class TheBannedModules(unittest.TestCase):
    def test_the_five_banned_modules_and_their_submodules(self):
        for module in ("pickle", "marshal", "shelve", "telnetlib", "ftplib",
                       "ftplib.x"):
            with self.subTest(module=module):
                self.assertTrue(imports.is_banned(module))

    def test_other_modules_are_not_banned(self):
        for module in ("json", "pickletools", "copyreg", "sqlite3", "os"):
            with self.subTest(module=module):
                self.assertFalse(imports.is_banned(module))


class TheSortKey(unittest.TestCase):
    def test_top_is_the_first_part(self):
        self.assertEqual(imports.top("os.path"), "os")
        self.assertEqual(imports.top("os"), "os")

    def test_case_is_ignored(self):
        self.assertEqual(imports.sort_key("Foo.Bar"), "foo.bar")
        ordered = sorted(["b", "A", "c.d", "C"], key=imports.sort_key)
        self.assertEqual(ordered, ["A", "b", "C", "c.d"])


class TheBoundNames(unittest.TestCase):
    def test_what_each_form_of_import_binds(self):
        tree = ast.parse(
            "import os\nimport os.path\nimport numpy as np\n"
            "import a.b as c\nfrom m import n\nfrom m import n as k\n"
            "from . import local\nfrom .rel import other\nfrom m import *\n")
        self.assertEqual(
            imports.aliases(tree),
            {"os": "os", "np": "numpy", "c": "a.b", "n": "m.n",
             "k": "m.n"})

    def test_a_chain_is_resolved_through_the_imports(self):
        tree = ast.parse("import numpy as np\nnp.linalg.norm(x)\n")
        known = imports.aliases(tree)
        call = tree.body[1].value
        self.assertEqual(imports.dotted(call.func, known),
                         "numpy.linalg.norm")

    def test_a_node_that_is_not_a_chain_has_no_path(self):
        call = ast.parse("f().x").body[0].value
        self.assertEqual(imports.dotted(call, {}), "")

    def test_the_calls_of_given_paths_come_in_file_order(self):
        tree = ast.parse(
            "from os import system as run\nimport os\n"
            "os.system(a)\nrun(b)\nother(c)\n")
        found = imports.called(tree, frozenset({"os.system"}))
        self.assertEqual([node.lineno for node in found], [3, 4])
