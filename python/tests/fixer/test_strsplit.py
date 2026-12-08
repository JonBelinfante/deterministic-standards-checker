# python-kind: test
import ast
from unittest import mock

from tests.fixer.helpers import InFolder, need_black
from tools.fixer import common, strsplit

WORDS = "word " * 20


def _as_is(source):
    return source


class TheSplit(InFolder):
    """Tests of the split."""

    def _split(self, source):
        self.put("a.py", source)
        with mock.patch.object(common, "run_black", _as_is):
            code, out, _ = self.call(strsplit.main, "a.py")
        self.assertEqual(ast.dump(ast.parse(self.got("a.py"))),
                         ast.dump(ast.parse(source)))
        return code, out, self.got("a.py")

    def _text(self, source):
        return self._split(source)[2]

    def _printed(self, source):
        return self._split(source)[1]

    def test_a_long_string_becomes_adjacent_ones_in_brackets(self):
        code, out, new = self._split(f'x = "{WORDS}"\n')
        self.assertEqual((code, out), (0, "1 strings split in 1 files\n"))
        self.assertTrue(new.startswith('x = ("word'))

    def test_inside_brackets_no_more_are_added(self):
        new = self._text(f'f(\n    "{WORDS}")\n')
        self.assertNotIn("((", new)

    def test_an_f_string_keeps_f_only_where_it_is_needed(self):
        new = self._text(f'x = f"{{a + b}} {WORDS}"\n')
        self.assertIn('f"{a + b}', new)
        self.assertIn('\n    "word', new)

    def test_what_cannot_be_split_is_left(self):
        for source in (
            f'x = "{"y" * 100}"\n',
            f'x = """{WORDS}"""\n',
            f'x = u"{WORDS}"\n',
            f'"""{WORDS}"""\n',
            'x = "short"\n',
            f'x = ("{"y" * 90}", "{"y" * 90}")\n',
            f"x = f\"{{len('{'y' * 90}')}}\"\n",
        ):
            with self.subTest(source=source[:12]):
                out, new = self._split(source)[1:]
                self.assertEqual(new, source)
                self.assertIn("0 strings split", out)

    def test_a_split_that_would_change_the_meaning_is_not_made(self):
        with mock.patch.object(strsplit, "_pieces",
                               return_value=['"a"', '+ "']):
            out = self._printed(f'x = "{WORDS}"\n')
        self.assertIn("0 strings split", out)

    def test_with_black_the_file_is_formatted_too(self):
        need_black(self)
        self.put("a.py", f'x="{WORDS}"\n')
        code = self.call(strsplit.main, "a.py")[0]
        self.assertEqual(code, 0)
        self.assertTrue(self.got("a.py").startswith('x = (\n    "word'))

    def test_a_change_of_meaning_is_refused(self):
        self.put("a.py", "x = 1\n")
        with mock.patch.object(common, "run_black", return_value="y = 2\n"):
            code, out, _ = self.call(strsplit.main, "a.py")
        self.assertEqual(code, 1)
        self.assertIn("REFUSED (differs): a.py", out)

    def test_a_missing_black_is_reported(self):
        self.put("a.py", "x = 1\n")
        with mock.patch.object(common.shutil, "which", return_value=None):
            code, err = self.call(strsplit.main, "a.py")[::2]
        self.assertEqual(code, 1)
        self.assertIn("strsplit: black is not on PATH", err)
