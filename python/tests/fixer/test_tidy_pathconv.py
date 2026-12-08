# python-kind: test
import ast
import contextlib
import io
import runpy
from unittest import mock

from tests.fixer.helpers import InFolder
from tools.fixer import pathconv, tidy

GUARDED = """\
import unittest


class T(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
"""


class TheTidy(InFolder):
    """Tests of the tidy."""

    def _tidy(self, name, source):
        self.put(name, source)
        code, out, _ = self.call(tidy.main, name)
        self.assertEqual((code, out), (0, "tidied 1\n"))
        return self.got(name)

    def test_a_test_loses_only_the_plain_guard(self):
        self.assertNotIn("__main__", self._tidy("tests/a.py", GUARDED))
        other = GUARDED.replace("unittest.main()", "run()")
        self.assertEqual(self._tidy("tests/b.py", other), other)

    def test_a_module_gets_all_after_future_or_the_docstring(self):
        body = "b: int = 1\na = c.d = 2\n_x = 3\n\n\ndef f():\n    pass\n"
        listed = '__all__ = [\n    "a",\n    "b",\n    "f",\n]'
        for head in ("from __future__ import annotations\n",
                     "\"\"\"M.\"\"\"\n"):
            with self.subTest(head=head):
                new = self._tidy("a.py", head + body)
                self.assertTrue(new.startswith(f"{head}\n{listed}\n"))
        self.assertTrue(self._tidy("a.py", body).startswith(f"\n{listed}"))

    def test_a_module_with_a_list_or_nothing_public_is_left(self):
        for source in ("__all__ = []\n\n\ndef f():\n    pass\n", "_x = 1\n"):
            with self.subTest(source=source):
                self.assertEqual(self._tidy("a.py", source), source)


CONVERTED = """\
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(os.path.dirname(os.path.join(HERE, "a")))
DATA = os.path.join(os.path.dirname(os.path.join(HERE, "a")), "b")
THERE = os.path.exists(os.path.join(HERE, "a"))
FILE = os.path.isfile(os.path.join(HERE, "a"))
NAME = os.path.basename(os.path.join(HERE, "a"))
LAST = os.path.basename(HERE) + os.path.basename(sys.argv.x)
SHOWN = print(f"{HERE}")
"""

LEFT = """\
import os

A = os.path.join("x", "./y")
B = os.path.join("x", "")
C = os.path.join("x/", "y")
D = os.path.relpath("x")
E = os.path.abspath("x")
F = os.path.join()
G = os.path.exists("x")
H = os.path.basename("x")
I = os.path.dirname("x")
J = os.path.join("x", start=1)
K = join("x")
L = os.sep.join("x")
"""


class TheConversion(InFolder):
    """Tests of the conversion."""

    def _convert(self, source):
        self.put("a.py", source)
        code, out, _ = self.call(pathconv.main, "a.py")
        self.assertEqual(code, 0)
        new = self.got("a.py")
        ast.parse(new)
        return out, new

    def _text(self, source):
        return self._convert(source)[1]

    def test_the_calls_that_agree_become_pathlib(self):
        out, new = self._convert(CONVERTED)
        self.assertIn("calls converted in 1 files", out)
        for expected in (
            "import sys\n",
            "from pathlib import Path\n",
            "HERE = str(Path(__file__).absolute().parent)",
            'UP = str(Path(HERE, "a").parent.parent)',
            'DATA = str(Path(Path(HERE, "a").parent, "b"))',
            'THERE = Path(HERE, "a").exists()',
            'FILE = Path(HERE, "a").is_file()',
            'NAME = Path(HERE, "a").name',
            "LAST = Path(HERE).name + Path(sys.argv.x).name",
        ):
            self.assertIn(expected, new)
        self.assertNotIn("import os\n", new)

    def test_a_call_inside_an_f_string_is_left(self):
        source = "import os\n\nA = f\"{os.path.join('a')}\"\n"
        out, new = self._convert(source)
        self.assertEqual(new, source)
        self.assertEqual(out, "0 calls converted in 0 files\n")

    def test_an_f_string_part_of_a_join_is_kept_as_written(self):
        new = self._text('import os\n\nA = os.path.join(B, f"x{C}")\n')
        self.assertIn('A = str(Path(B, f"x{C}"))', new)

    def test_what_would_differ_is_left(self):
        out, new = self._convert(LEFT)
        self.assertEqual(new, LEFT)
        self.assertEqual(out, "0 calls converted in 0 files\n")

    def test_os_stays_when_it_is_still_used(self):
        new = self._text(
            "import os\n\nA = os.path.join('a')\nB = os.sep\n")
        self.assertIn("import os\n", new)

    def test_where_the_import_goes(self):
        call = 'A = os.path.join("a")\n'
        for head, expected in (
            ("import os\nimport re\n", "from pathlib import Path\nimport re"),
            ("import ast\nimport os\n", "from pathlib import Path\n\nA"),
            ("from __future__ import annotations\nimport zzz\n",
             "from pathlib import Path\nimport zzz"),
            ("", "from pathlib import Path\nA"),
            ("from pathlib import Path\n", "from pathlib import Path\n\nA"),
        ):
            with self.subTest(head=head):
                new = self._text(f"{head}\n{call}" if head else call)
                self.assertIn(expected, new)
                self.assertEqual(new.count("import Path"), 1)

    def test_a_file_that_gives_path_another_meaning_is_left(self):
        for other in ("from x import Path\n", "class Path:\n    pass\n",
                      "Path = 1\n"):
            with self.subTest(other=other):
                source = f'{other}A = os.path.join("a")\n'
                out, new = self._convert(source)
                self.assertEqual(new, source)
                self.assertIn("left (another Path): a.py", out)


class TheCommandLines(InFolder):
    """Tests of the command lines."""

    def test_every_tool_runs_as_a_module(self):
        for name in ("digest", "docs", "namemap", "overrides", "pathconv",
                     "pyfix", "statics", "strsplit", "tidy"):
            with self.subTest(name=name):
                out = io.StringIO()
                with (
                    mock.patch("sys.argv", [name, "--help"]),
                    contextlib.redirect_stdout(out),
                    self.assertRaises(SystemExit) as stopped,
                ):
                    runpy.run_module(f"tools.fixer.{name}",
                                     run_name="__main__")
                self.assertEqual(stopped.exception.code, 0)
                self.assertIn("usage:", out.getvalue())
