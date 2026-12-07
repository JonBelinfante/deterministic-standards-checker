# python-kind: test
import unittest

from pythoncheck.syntax import kind


class TheDeclaration(unittest.TestCase):
    def test_each_profile_is_read_from_line_1(self):
        for profile in ("script", "library", "test"):
            with self.subTest(profile=profile):
                text = f"# python-kind: {profile}\nx = 1\n"
                self.assertEqual(kind.read(text), profile)

    def test_line_2_is_read_after_a_shebang(self):
        text = "#!/usr/bin/env python3\n# python-kind: script\nx = 1\n"
        self.assertEqual(kind.read(text), "script")

    def test_line_2_is_not_read_without_a_shebang(self):
        text = "import sys\n# python-kind: script\n"
        self.assertIsNone(kind.read(text))

    def test_line_3_is_never_read(self):
        text = "#!/usr/bin/env python3\nimport sys\n# python-kind: script\n"
        self.assertIsNone(kind.read(text))

    def test_a_declaration_with_nothing_else_on_the_file_is_read(self):
        self.assertEqual(kind.read("# python-kind: test"), "test")

    def test_a_shebang_alone_has_no_declaration(self):
        self.assertIsNone(kind.read("#!/usr/bin/env python3"))
        self.assertIsNone(kind.read("#!/usr/bin/env python3\n"))

    def test_an_empty_file_has_no_declaration(self):
        self.assertIsNone(kind.read(""))

    def test_a_misspelt_profile_is_not_valid(self):
        for profile in ("scripts", "Script", "lib", "tests", "", "script "):
            with self.subTest(profile=profile):
                self.assertIsNone(kind.read(f"# python-kind: {profile}\n"))

    def test_the_text_must_be_exact(self):
        for line in (
            "#python-kind: script",
            "# python-kind:script",
            "#  python-kind: script",
            "# Python-Kind: script",
            "# python_kind: script",
            "  # python-kind: script",
        ):
            with self.subTest(line=line):
                self.assertIsNone(kind.read(line + "\n"))

    def test_the_first_of_two_declarations_is_the_one_read(self):
        text = "# python-kind: library\n# python-kind: script\n"
        self.assertEqual(kind.read(text), "library")

    def test_a_declaration_inside_a_docstring_is_not_read(self):
        text = '"""\n# python-kind: script\n"""\n'
        self.assertIsNone(kind.read(text))

    def test_a_blank_first_line_means_no_declaration(self):
        self.assertIsNone(kind.read("\n# python-kind: script\n"))

    def test_the_profiles_are_the_three_of_the_standard(self):
        self.assertEqual(kind.PROFILES, ("script", "library", "test"))
