# python-kind: test
from unittest import mock

from tests.fixer.helpers import InFolder, need_black
from tools.fixer import common, layout, pyfix

LONG = "word " * 20


class TheComments(InFolder):
    """Tests of the comments."""

    def test_a_long_block_is_reflowed_once(self):
        text = f"# {LONG}\n# {LONG}\nx = 1\n"
        lines = layout.reflow_comments(text).split("\n")
        self.assertTrue(all(len(line) <= 72 for line in lines))
        self.assertEqual(" ".join(lines).split().count("word"), 40)

    def test_a_short_line_after_a_long_one_joins_the_block(self):
        new = layout.reflow_comments(f"# {LONG}\n# tail\nx = 1\n")
        self.assertTrue(new.endswith("word tail\nx = 1\n"))

    def test_what_is_not_a_plain_comment_is_left(self):
        for text in (
            f"x = 1  # {LONG}\n",
            f"# - {LONG}\n",
            f"# Requires: {LONG}\n",
            f"#{LONG}\n",
            "# short\n",
        ):
            with self.subTest(text=text[:12]):
                self.assertEqual(layout.reflow_comments(text), text)

    def test_a_neighbour_of_another_indent_is_not_joined(self):
        text = f"if x:\n    # {LONG}\n# left alone\n    pass\n"
        self.assertIn("\n# left alone\n", layout.reflow_comments(text))


class TheDocstrings(InFolder):
    """Tests of the docstrings."""

    def _flowed(self, body):
        return layout.reflow_docstrings(f"def f():\n{body}    pass\n")

    def test_a_plain_paragraph_is_reflowed_with_its_summary(self):
        body = f'    """{LONG}\n\n    Args:\n        a.\n    """\n'
        out = self._flowed(body)
        self.assertTrue(all(len(line) <= 72 for line in out.split("\n")))
        self.assertIn('    """word', out)

    def test_a_summary_on_its_own_line_stays_there(self):
        out = self._flowed(f'    """\n    {LONG}\n    """\n')
        self.assertTrue(out.startswith('def f():\n    """\n    word'))

    def test_a_closing_quote_after_text_is_kept(self):
        out = self._flowed(f'    """Sum.\n\n    {LONG}end."""\n')
        self.assertIn('end."""', out)

    def test_lists_and_mixed_indents_are_left(self):
        for body in (
            f'    """S.\n\n    - {LONG}\n    """\n',
            f'    """S.\n\n    {LONG}\n      deeper\n    """\n',
        ):
            with self.subTest(body=body[:30]):
                self.assertEqual(self._flowed(body),
                                 f"def f():\n{body}    pass\n")

    def test_short_one_line_and_other_quotes_are_left(self):
        for body in (
            '    """S.\n\n    Short.\n    """\n',
            f'    """{LONG}"""\n',
            f"    '''{LONG}\n    '''\n",
        ):
            with self.subTest(body=body[:12]):
                self.assertEqual(self._flowed(body),
                                 f"def f():\n{body}    pass\n")


class TheFix(InFolder):
    """Tests of the fix."""

    def test_the_kind_imports_and_layout_are_fixed(self):
        need_black(self)
        self.put("python/pkg/mod.py", "from .a import b\nx=b\n")
        code, out, _ = self.call(pyfix.main, "fix", "python/pkg/mod.py")
        self.assertEqual((code, out), (0, "1 of 1 files changed or kept\n"))
        self.assertEqual(self.got("python/pkg/mod.py"),
                         "# python-kind: library\nfrom pkg.a import b\n\n"
                         "x = b\n")

    def test_a_test_after_a_shebang_keeps_a_kind_it_has(self):
        need_black(self)
        new = layout.fix_text("tests/a.py", "#!/bin/py\nx = 1\n")
        self.assertEqual(new.split("\n")[1], "# python-kind: test")
        kept = "# python-kind: script\nx = 1\n"
        self.assertEqual(layout.fix_text("a.py", kept), kept)

    def test_a_change_of_meaning_is_refused(self):
        self.put("a.py", "x = 1\n")
        with mock.patch.object(common, "run_black", return_value="y = 2\n"):
            code, out, _ = self.call(pyfix.main, "fix", "a.py")
        self.assertEqual(code, 1)
        self.assertIn("REFUSED (differs): a.py", out)
        self.assertEqual(self.got("a.py"), "x = 1\n")
