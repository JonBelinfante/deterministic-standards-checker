# python-kind: test
"""The vendored copy of covtrace is what its SOURCE file says.

It has the same files and the same SHA-256 for each. The test reads the
files only, and runs with:
python3 -B -m unittest tools.test_vendored
"""

from __future__ import annotations

from pathlib import Path
import unittest

from tools import vendor_covtrace as vendor

FOLDER = vendor.TARGET
ENCODING = "utf-8"


def recorded() -> dict[str, object]:
    """Read the SOURCE file.

    Returns:
        The facts of the header, and under `files` the SHA-256 of each
        file by name.
    """
    text = (FOLDER / "SOURCE").read_text(encoding=ENCODING)
    header, _, table = text.partition("\n\n")
    facts = dict(line.split(": ", 1) for line in header.splitlines())
    rows = (line.split("  ", 1) for line in table.splitlines())
    facts["files"] = {name: sha for sha, name in rows}
    return facts


class TheVendoredCopy(unittest.TestCase):
    def test_it_names_where_it_came_from(self):
        facts = recorded()
        self.assertEqual(facts["repository"], vendor.REPOSITORY)
        self.assertRegex(facts["commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(facts["version"], r"^\d+\.\d+\.\d+$")

    def test_it_has_the_files_it_says_and_no_others(self):
        self.assertEqual(sorted(recorded()["files"]),
                         vendor.files_of(FOLDER))

    def test_every_file_is_what_was_recorded(self):
        for name, sha in recorded()["files"].items():
            with self.subTest(file=name):
                self.assertEqual(vendor.digest(FOLDER / name), sha)

    def test_the_source_file_is_the_one_the_tool_would_write(self):
        facts = recorded()
        text = (FOLDER / "SOURCE").read_text(encoding=ENCODING)
        self.assertEqual(
            text, vendor.source_text(FOLDER, facts["commit"],
                                     facts["version"]))

    def test_the_version_in_the_copy_is_the_recorded_one(self):
        init = FOLDER / "covtrace" / "__init__.py"
        self.assertIn(f'"{recorded()["version"]}"',
                      init.read_text(encoding=ENCODING))

    def test_the_version_is_read_from_a_checkout(self):
        self.assertEqual(vendor.version_of(FOLDER), recorded()["version"])


class TheCommand(unittest.TestCase):
    def test_a_usage_error_is_exit_two(self):
        self.assertEqual(vendor.main([]), 2)
        self.assertEqual(vendor.main(["a", "b"]), 2)

    def test_git_that_fails_is_a_vendor_error(self):
        with self.assertRaises(vendor.VendorError):
            vendor.git(Path("/no/such/folder"), "status")
