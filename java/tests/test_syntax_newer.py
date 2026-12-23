# python-kind: test
"""The six forms that are newer than Java 21, found by name (Java decision 005)."""

import unittest

from javacheck.syntax.lexer import lex
from javacheck.syntax.newer import find_in_tokens, template_at
from javacheck.syntax.parse import parse


def first_form(text):
    """Give the raw offset of the first token or text form, or None."""
    return find_in_tokens(lex(text).tokens)


def states(text):
    result = parse(text.encode("utf-8"))
    return result.state, result.newer_at


class TheUnderscore(unittest.TestCase):
    def test_an_unnamed_variable_or_pattern(self):
        for text in ("int _ = 1;", "catch (E _)", "o instanceof R(var _)", "_ -> 1", "case R(_)"):
            with self.subTest(text=text):
                self.assertEqual(first_form(text), text.index("_"))

    def test_an_underscore_inside_a_name_is_a_name(self):
        for text in ("int a_b = 1;", "int _a = 1; int b_;", "int __ = 1;", "int $_ = 1;"):
            with self.subTest(text=text):
                self.assertIsNone(first_form(text))

    def test_an_underscore_in_a_literal_or_comment_is_not_a_form(self):
        self.assertIsNone(first_form('String s = "_"; char c = \'_\'; // _\n/* _ */ int x = 1_0;'))


class ThePrimitivePatterns(unittest.TestCase):
    def test_a_primitive_in_instanceof_or_a_case(self):
        for text, word in (
            ("o instanceof int", "int"),
            ("o instanceof int i", "int"),
            ("o instanceof final long l", "long"),
            ("case int i ->", "int"),
            ("case final double d:", "double"),
            ("case boolean b ->", "boolean"),
        ):
            with self.subTest(text=text):
                self.assertEqual(first_form(text), text.index(word))

    def test_every_primitive_word(self):
        for word in ("boolean", "byte", "short", "char", "int", "long", "float", "double"):
            with self.subTest(word=word):
                self.assertEqual(first_form(f"x instanceof {word} v"), len("x instanceof "))

    def test_what_stays_java_21(self):
        for text in (
            "o instanceof int[] a",
            "o instanceof Integer i",
            "case R(int x, long y) ->",
            "o instanceof R(int x)",
            "case 1 ->",
            "case int.class ->",
            "int x = 1;",
            "switch (n) { default -> 1; }",
        ):
            with self.subTest(text=text):
                self.assertIsNone(first_form(text))

    def test_a_leader_at_the_end_of_the_tokens(self):
        for text in ("case", "case final", "x instanceof"):
            with self.subTest(text=text):
                self.assertIsNone(first_form(text))
        self.assertEqual(first_form("case int"), 5)

    def test_the_first_form_wins(self):
        self.assertEqual(first_form("case int i -> _"), 5)
        self.assertEqual(first_form("int _ = 1; o instanceof int i"), 4)


class TheStringTemplate(unittest.TestCase):
    def test_a_template_in_a_string_or_a_text_block(self):
        for text in ('"a \\{x}"', '"\\{x}"', '"""\n  a \\{x}\n  """', '"\\\\\\{x}"'):
            with self.subTest(text=text):
                self.assertTrue(template_at(text, 0))

    def test_what_is_not_a_template(self):
        for text in ('"a \\\\{x}"', '"a {x}"', '"a"', '"""\n a\n """', '"a\n \\{x}"', '"a', "'a'", "x"):
            with self.subTest(text=text):
                self.assertFalse(template_at(text, 0))

    def test_a_template_after_the_start(self):
        text = 'String s = STR."a \\{x}";'
        self.assertTrue(template_at(text, text.index('"')))
        self.assertFalse(template_at(text, 0))

    def test_a_text_block_that_never_ends(self):
        self.assertFalse(template_at('"""\n a', 0))

    def test_a_template_is_newer_in_a_whole_file(self):
        text = 'class A { String s = STR."a \\{x}"; }'
        self.assertEqual(states(text), ("newer", text.index('"')))

    def test_a_template_in_a_comment_is_a_comment(self):
        self.assertEqual(states('class A { /* "\\{x}" */ // "\\{x}"\n }')[0], "parsed")


class TheWholeFile(unittest.TestCase):
    def test_each_form_gives_the_newer_state(self):
        for text, marker in (
            ("class A { void f() { int _ = 1; } }", "_ ="),
            ('class A { String s = STR."\\{x}"; }', '"\\{'),
            ("void main() { }", "void"),
            ("import module java.base;\nclass A { }", "import"),
            ("class A { A() { f(); super(); } }", "f()"),
            ("class A { boolean f(Object o) { return o instanceof int i; } }", "int i"),
            ("class A { void f(Object o) { switch (o) { case int i -> { } } } }", "int i"),
        ):
            offset = text.index(marker)
            with self.subTest(text=text):
                self.assertEqual(states(text), ("newer", offset))

    def test_the_look_alikes_are_java_21(self):
        for text in (
            "class A { int a_b; int _c; }",
            "import module.x.Y;\nclass A { }",
            "class module { module module; }",
            'class A { String s = "\\\\{"; /* \\{ */ }',
            "class A { A() { super(); } A(int a) { this(a); } }",
            "class A { boolean f(Object o) { return o instanceof int[] a; } }",
            "record R(int x) { }\nclass A { boolean f(Object o) { return o instanceof R(int x); } }",
        ):
            with self.subTest(text=text):
                self.assertEqual(states(text)[0], "parsed")

    def test_a_file_with_a_plain_error_and_no_form_is_not_newer(self):
        for text in ("class A { int ; }", "class A { void f() { int = 1; } }", "class"):
            with self.subTest(text=text):
                self.assertEqual(states(text), ("not-parsed", None))

    def test_the_offset_counts_raw_characters_after_an_escape(self):
        text = "class A { String s = \"\\u0041\"; int _ = 1; }"
        self.assertEqual(states(text), ("newer", text.index("_ =")))


if __name__ == "__main__":
    unittest.main()
