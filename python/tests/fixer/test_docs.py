# python-kind: test
import ast
import json

from tests.fixer.helpers import InFolder
from tools.fixer import common, docs, docstrings

SOURCE = """\
#!/usr/bin/env python3
# python-kind: script
import os

LIMIT = 1


# Kept above its function.
@property
def first(self):
    return os


class Thing:
    @staticmethod
    def make(value, *rest, **more) -> int:
        yield value

    def _hidden(self):
        return 1


if LIMIT:
    def second(value) -> None:
        '''Old words.'''


def third() -> str:
    return ""
"""

ENTRIES = {
    "<module>": {"summary": "A module."},
    "first": {"summary": "Give os.", "returns": "The module."},
    "Thing": {"summary": "A thing.", "body": "One.\n\nTwo.",
              "attributes": {"value": "The value."}},
    "Thing.make": {"summary": "Make.",
                   "args": {"value": "A.", "*rest": "B.", "**more": "C."},
                   "yields": "The value.",
                   "raises": {"KeyError": "Never."}},
    "second": {"summary": "Do nothing.", "args": {"value": "Ignored."}},
    "third": {"summary": "Give nothing.", "returns": "An empty text."},
}


def _needs(source):
    return docstrings.needs(ast.parse(source).body[0])


class TheList(InFolder):
    """Tests of the list."""

    def test_what_needs_wording_is_listed_with_its_signature(self):
        self.put("a.py", SOURCE)
        self.put("b.py", '"""Done."""\n')
        code, out, _ = self.call(docs.main, "list", "a.py", "b.py")
        self.assertEqual(code, 0)
        self.assertNotIn("b.py", out)
        self.assertNotIn("_hidden", out)
        for expected in (
            "  <module> L1 [no docstring]",
            "args=['value', 'rest', 'more'] yields",
            "[missing Args] args=['value']",
            "was: Old words.",
            "third",
        ):
            self.assertIn(expected, out)

    def test_what_a_function_needs(self):
        self.assertIsNone(_needs('def f():\n    """S."""\n    return\n'))
        self.assertEqual(
            _needs('def f(a):\n    """S."""\n    return a\n'),
            "missing Args, Returns")
        self.assertIsNone(_needs(
            'def f() -> None:\n    """S."""\n    lambda: 1\n'))
        self.assertIsNone(_needs('class C:\n    """S."""\n'))


class TheApply(InFolder):
    """Tests of the apply."""

    def _apply(self, source, entries):
        self.put("a.py", source)
        self.put("text.json", json.dumps({"a.py": entries}))
        return self.call(docs.main, "apply", "text.json")

    def test_docstrings_are_written_in_google_form(self):
        code, out, _ = self._apply(SOURCE, ENTRIES)
        self.assertEqual((code, out), (0, "1 of 1 files written\n"))
        new = self.got("a.py")
        for expected in (
            '# python-kind: script\n"""A module."""\nimport os\n',
            '"""Give os.\n\n    Returns:\n        The module.\n    """',
            "            *rest: B.\n",
            '"""A thing.\n\n    One.\n\n    Two.\n\n    Attributes:',
            '"""Do nothing.',
        ):
            self.assertIn(expected, new)
        self.assertNotIn("Old words", new)
        ast.parse(new)

    def test_a_decorated_method_gets_its_docstring_above_the_decorator(self):
        source = ("class C:\n    # Note.\n    @property\n    def a(self):\n"
                  "        return 1\n")
        code = self._apply(source, {"C": {"summary": "A class."}})[0]
        self.assertEqual(code, 0)
        self.assertTrue(self.got("a.py").startswith(
            'class C:\n    """A class."""\n\n    # Note.\n    @property'))

    def test_what_cannot_be_written_is_refused(self):
        long = {"summary": "x" * 80, "returns": "R."}
        wide = {"summary": "word " * 20, "returns": "R."}
        for source, entries, reason in (
            (SOURCE, {"missing": {"summary": "S."}}, "no such definition"),
            (SOURCE, {"third": long}, "summary too long"),
            (SOURCE, {"third": wide}, "too long"),
            (SOURCE, {"third": {"summary": "S."}}, "needs returns"),
            (SOURCE, {"second": {"summary": "S."}}, "missing args"),
            ("def f(): pass\n", {"f": {"summary": "S."}}, "on the def line"),
            ("def f(:\n", {}, "a.py"),
        ):
            with self.subTest(reason=reason):
                code, out, _ = self._apply(source, entries)
                self.assertEqual(code, 1)
                self.assertIn("REFUSED a.py", out)
                self.assertIn(reason, out)
                self.assertEqual(self.got("a.py"), source)

    def test_a_private_function_needs_no_wording_for_its_parts(self):
        source = "def _f(a):\n    return a\n"
        new = docstrings.apply_entries(source, {"_f": {"summary": "S."}})
        self.assertIn('    """S."""\n', new)

    def test_a_change_beyond_a_docstring_is_refused(self):
        with self.assertRaisesRegex(common.FixerError, "other than"):
            docstrings.apply_entries(
                "def f():\n    '''A.'''; x = 1\n", {"f": {"summary": "S."}})

    def test_a_module_that_is_only_a_header_gets_a_docstring(self):
        new = docstrings.apply_entries(
            "# python-kind: library", {"<module>": {"summary": "S."}})
        self.assertEqual(new, '# python-kind: library\n"""S."""')

    def test_a_definition_whose_body_is_only_a_docstring_stays(self):
        new = docstrings.apply_entries(
            'class C:\n    """Old."""\n', {"C": {"summary": "New."}})
        self.assertEqual(new, 'class C:\n    """New."""\n')
