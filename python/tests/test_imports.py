# python-kind: test
"""The import facts (F-3): groups, banned modules and the sort key."""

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


if __name__ == "__main__":
    unittest.main()
