"""The vendored copy of covtrace is exactly what its SOURCE file says: the same files and the same SHA-256 of each. It reads the
files only: python3 -B -m unittest tools.test_vendored (repository root)."""
import os
import unittest

from tools import vendor_covtrace as vendor

FOLDER = vendor.TARGET


def recorded() -> dict:
    with open(os.path.join(FOLDER, "SOURCE"), encoding="utf-8") as f:
        text = f.read()
    header, _, table = text.partition("\n\n")
    facts = dict(line.split(": ", 1) for line in header.splitlines())
    facts["files"] = dict((name, sha) for sha, name in (line.split("  ", 1) for line in table.splitlines()))
    return facts


class TheVendoredCopy(unittest.TestCase):
    def test_it_names_where_it_came_from(self):
        facts = recorded()
        self.assertEqual(facts["repository"], vendor.REPOSITORY)
        self.assertRegex(facts["commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(facts["version"], r"^\d+\.\d+\.\d+$")

    def test_it_has_the_files_it_says_and_no_others(self):
        self.assertEqual(sorted(recorded()["files"]), vendor.files_of(FOLDER))

    def test_every_file_is_what_was_recorded(self):
        for name, sha in recorded()["files"].items():
            with self.subTest(file=name):
                self.assertEqual(vendor.digest(os.path.join(FOLDER, name)), sha)

    def test_the_source_file_is_the_one_the_tool_would_write(self):
        facts = recorded()
        with open(os.path.join(FOLDER, "SOURCE"), encoding="utf-8") as f:
            self.assertEqual(f.read(), vendor.source_text(FOLDER, facts["commit"], facts["version"]))

    def test_the_version_in_the_copy_is_the_recorded_one(self):
        with open(os.path.join(FOLDER, "covtrace", "__init__.py"), encoding="utf-8") as f:
            self.assertIn(f'"{recorded()["version"]}"', f.read())


if __name__ == "__main__":
    unittest.main()
