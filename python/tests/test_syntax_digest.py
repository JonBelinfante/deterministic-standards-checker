# python-kind: test
"""The syntax module gives the same facts on every Python (S-9; AC1)."""
import json
import unittest

from pythoncheck.syntax import parse
from tests import syntax_facts


class TheDigest(unittest.TestCase):
    def test_every_fixture_has_the_recorded_digest(self):
        recorded = json.loads(syntax_facts.DIGEST.read_text(encoding="utf-8"))
        found = syntax_facts.digests()
        self.assertEqual(sorted(found), sorted(recorded))
        for name in found:
            with self.subTest(name=name):
                self.assertEqual(found[name], recorded[name])

    def test_the_digest_changes_when_a_file_changes(self):
        base = syntax_facts.digest(b"x = 1\n")
        self.assertNotEqual(base, syntax_facts.digest(b"x = 2\n"))
        self.assertEqual(base, syntax_facts.digest(b"x = 1\n"))


class TheFixtures(unittest.TestCase):
    def read(self, name):
        return parse.parse((syntax_facts.FOLDER / name).read_bytes())

    def test_the_good_files_parse(self):
        for name in ("grammar.py", "decorated.py", "small_test.py",
                     "no_final_newline.py", "crlf.py", "bom.py", "empty.py"):
            with self.subTest(name=name):
                result = self.read(name)
                self.assertIsNone(result.error)
                self.assertIsNotNone(result.module)

    def test_the_broken_files_do_not(self):
        for name in ("broken_def.py", "broken_bracket.py",
                     "broken_indent.py"):
            with self.subTest(name=name):
                self.assertEqual(self.read(name).error.kind, "syntax")

    def test_the_files_with_newer_forms_are_found_on_every_python(self):
        expected = {"newer_except.py": "except without brackets",
                    "newer_default.py": "type-parameter default",
                    "newer_template.py": "template string"}
        for name, form in expected.items():
            with self.subTest(name=name):
                self.assertEqual([item.form for item in self.read(name).newer],
                                 [form])

    def test_the_byte_faults_are_found(self):
        self.assertIsNotNone(self.read("null_byte.py").error)
        self.assertFalse(self.read("invalid_utf8.py").decoded.valid)
        self.assertTrue(self.read("bom.py").decoded.bom)
        self.assertTrue(self.read("crlf.py").decoded.cr)
