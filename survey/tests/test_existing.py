# python-kind: test
"""The findings of the Python standard in the measured files."""

import unittest

from survey import existing
from survey.tests.helpers import Folder, lines_of


class TheFindings(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)

    def rules(self, path: str, source: str) -> list[tuple[str, int]]:
        """Write one file and give its findings.

        Args:
            path: The path relative to the root.
            source: The text.

        Returns:
            The rule and line of each finding.
        """
        self.folder.write(path, source)
        modules = self.folder.load([path.split("/")[0]])
        return [(item.rule, item.line) for item in existing.find(modules)]

    def test_lines_are_those_on_disk_when_a_profile_is_added(self):
        source = lines_of('"""Doc."""', "", "x = '%s' % y")
        found = self.rules("pkg/a.py", source)
        self.assertIn(("PYT-IDIOM-002", 3), found)

    def test_lines_are_kept_when_the_profile_is_declared(self):
        source = lines_of(
            "# python-kind: library", '"""Doc."""', "", "x = '%s' % y",
        )
        self.assertIn(("PYT-IDIOM-002", 4), self.rules("pkg/a.py", source))

    def test_a_profile_is_added_after_a_shebang(self):
        source = lines_of(
            "#!/usr/bin/env python3",
            '"""Doc."""',
            "",
            "x = '%s' % y",
            'if __name__ == "__main__":',
            "    pass",
        )
        self.assertIn(("PYT-IDIOM-002", 4), self.rules("pkg/a.py", source))

    def test_the_added_declaration_is_not_on_disk(self):
        module_data = b"x = 1\n"
        self.folder.write("pkg/a.py", "x = 1\n")
        module = self.folder.load(["pkg"])[0]
        data, added = existing.declared_bytes(module)
        self.assertEqual(data, b"# python-kind: library\n" + module_data)
        self.assertEqual(added, 0)

    def test_context_files_are_not_judged(self):
        self.folder.write("ctx/a.py", "x = '%s' % y\n")
        modules = self.folder.load([], ["ctx"])
        self.assertEqual(existing.find(modules), [])
