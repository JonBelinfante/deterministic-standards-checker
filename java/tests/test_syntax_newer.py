# python-kind: test
"""The six forms newer than Java 21, found by name (decision 005)."""

import unittest

from javacheck.syntax.lexer import lex
from javacheck.syntax.newer import as_java21, find_all_in_tokens, template_at
from javacheck.syntax.parse import parse


def first_form(text):
    """Give the raw offset of the first token or text form, or None.

    Args:
        text: The text.

    Returns:
        The result.
    """
    tokens = lex(text).tokens
    found = find_all_in_tokens(tokens)
    return tokens[found[0]].start if found else None


def states(text):
    """Give the states.

    Args:
        text: The text.

    Returns:
        The result.
    """
    result = parse(text.encode("utf-8"))
    return result.state, result.newer_at


class TheUnderscore(unittest.TestCase):
    def test_an_unnamed_variable_or_pattern(self):
        for text in (
            "int _ = 1;",
            "catch (E _)",
            "o instanceof R(var _)",
            "_ -> 1",
            "case R(_)",
        ):
            with self.subTest(text=text):
                self.assertEqual(first_form(text), text.index("_"))

    def test_an_underscore_inside_a_name_is_a_name(self):
        for text in (
            "int a_b = 1;",
            "int _a = 1; int b_;",
            "int __ = 1;",
            "int $_ = 1;",
        ):
            with self.subTest(text=text):
                self.assertIsNone(first_form(text))

    def test_an_underscore_in_a_literal_or_comment_is_not_a_form(self):
        self.assertIsNone(
            first_form(
                "String s = \"_\"; char c = '_'; // _\n/* _ */ int x = 1_0;"
            )
        )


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
        for word in (
            "boolean",
            "byte",
            "short",
            "char",
            "int",
            "long",
            "float",
            "double",
        ):
            with self.subTest(word=word):
                self.assertEqual(
                    first_form(f"x instanceof {word} v"), len("x instanceof ")
                )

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
        for text in (
            '"a \\{x}"',
            '"\\{x}"',
            '"""\n  a \\{x}\n  """',
            '"\\\\\\{x}"',
        ):
            with self.subTest(text=text):
                self.assertTrue(template_at(text, 0))

    def test_what_is_not_a_template(self):
        for text in (
            '"a \\\\{x}"',
            '"a {x}"',
            '"a"',
            '"""\n a\n """',
            '"a\n \\{x}"',
            '"a',
            "'a'",
            "x",
        ):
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
        self.assertEqual(
            states('class A { /* "\\{x}" */ // "\\{x}"\n }')[0], "parsed"
        )


class TheWholeFile(unittest.TestCase):
    def test_each_form_gives_the_newer_state(self):
        for text, marker in (
            ("class A { void f() { int _ = 1; } }", "_ ="),
            ('class A { String s = STR."\\{x}"; }', '"\\{'),
            ("void main() { }", "void"),
            ("import module java.base;\nclass A { }", "import"),
            ("class A { A() { f(); super(); } }", "f()"),
            (
                "class A { boolean f(Object o) { return o "
                "instanceof int i; } }",
                "int i",
            ),
            (
                "class A { void f(Object o) { switch (o) { case "
                "int i -> { } } } }",
                "int i",
            ),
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
            "record R(int x) { }\nclass A { boolean f(Object o) { "
            "return o instanceof R(int x); } }",
        ):
            with self.subTest(text=text):
                self.assertEqual(states(text)[0], "parsed")

    def test_a_file_with_a_plain_error_and_no_form_is_not_newer(self):
        for text in (
            "class A { int ; }",
            "class A { void f() { int = 1; } }",
            "class",
        ):
            with self.subTest(text=text):
                self.assertEqual(states(text), ("not-parsed", None))

    def test_the_offset_counts_raw_characters_after_an_escape(self):
        text = 'class A { String s = "\\u0041"; int _ = 1; }'
        self.assertEqual(states(text), ("newer", text.index("_ =")))


def reports(text):
    """Give the reports.

    Args:
        text: The text.

    Returns:
        The result.
    """
    return parse(text.encode("utf-8")).newer_reports


class TheReportedOffsets(unittest.TestCase):
    """Where each fault is reported, not always the first token."""

    def test_each_form_is_reported_where_the_standard_says(self):
        for text, marker in (
            ("class A { void f() { int _ = 1; } }", "_ ="),
            ('class A { String s = STR."\\{x}"; }', "STR"),
            ("void main() { }", "main"),
            ("public static int count = 1;", "count"),
            ("import module java.base;\nclass A { }", "import"),
            ("class A { A() { f(); super(); } }", "f()"),
            (
                "class A { boolean f(Object o) { return o "
                "instanceof int i; } }",
                "int i",
            ),
        ):
            with self.subTest(text=text):
                self.assertEqual(reports(text), (text.index(marker),))

    def test_every_fault_is_reported_in_order(self):
        text = "class A { int a = 1; int _ = 2; int _ = 3; }"
        self.assertEqual(reports(text)[0], text.index("_ ="))
        self.assertEqual(
            len(reports("class A { int _ = 1; int _ = 2; int _ = 3; }")), 3
        )
        text = "class A { A() { f(); g(); super(); } }"
        self.assertEqual(reports(text), (text.index("f()"), text.index("g()")))

    def test_a_field_is_reported_at_its_first_name(self):
        self.assertEqual(reports("int a, b;"), (4,))

    def test_a_parsed_file_has_none(self):
        self.assertEqual(reports("class A { }"), ())
        self.assertEqual(reports("class A {"), ())

    def test_the_first_offset_stays_the_first_token(self):
        self.assertEqual(parse(b"public void main() { }").newer_at, 0)

    def test_a_template_with_no_dot_before_it_is_reported_at_the_string(self):
        text = 'class A { String s = "\\{x}"; }'
        self.assertEqual(reports(text), (text.index('"'),))


class TheNewerFormBesideAnotherError(unittest.TestCase):
    def test_a_syntax_error_elsewhere_means_not_parsed(self):
        for text in (
            "class A { void f() { int _ = 1 } }",
            "class A { boolean f(Object o) { return o instanceof int i } }",
            "class A { void f() { int _ = 1; } int ; }",
        ):
            with self.subTest(text=text):
                self.assertEqual(states(text), ("not-parsed", None))

    def test_a_record_pattern_with_unnamed_components_is_newer(self):
        text = (
            "class A { boolean f(Object o) { return o instanceof R(_, "
            "var _); } }"
        )
        self.assertEqual(reports(text), (text.index("_,"), text.index("_)")))

    def test_an_unnamed_call_argument_is_not_a_form_of_java_21(self):
        self.assertEqual(
            states("class A { void f() { g(_); } }"), ("not-parsed", None)
        )

    def test_two_kinds_of_form_are_both_reported(self):
        text = "class A { int _ = 1; A() { f(); super(); } }"
        self.assertEqual(states(text)[0], "newer")

    def test_a_form_before_a_refused_form_is_kept(self):
        text = "class A { int _ = 1; A() { f(); super(); } }"
        self.assertEqual(reports(text), (text.index("_ ="), text.index("f()")))


class TheTokensOfTheForms(unittest.TestCase):
    def test_find_all_gives_every_index(self):
        tokens = lex("int _ = 1; o instanceof int i; case long n").tokens
        self.assertEqual(
            [tokens[index].text for index in find_all_in_tokens(tokens)],
            ["_", "int", "long"],
        )

    def test_as_java21_turns_forms_into_names(self):
        tokens = lex("o instanceof int i; int _ = 1;").tokens
        found = find_all_in_tokens(tokens)
        names = as_java21(tokens, found)
        self.assertEqual(len(names), len(tokens))
        self.assertTrue(all(names[item].kind == "ident" for item in found))
        self.assertEqual(
            [names[item].start for item in found],
            [tokens[item].start for item in found],
        )

    def test_a_lone_underscore_in_a_pattern_gets_a_type_before_it(self):
        tokens = lex("o instanceof R(_, _)").tokens
        names = as_java21(tokens, find_all_in_tokens(tokens))
        self.assertEqual(
            [token.text for token in names][3:],
            ["(", "Object", "_", ",", "Object", "_", ")"],
        )

    def test_an_underscore_in_a_lambda_list_stays_one_name(self):
        tokens = lex("x = (_, b) -> b").tokens
        names = as_java21(tokens, find_all_in_tokens(tokens))
        self.assertEqual(len(names), len(tokens))

    def test_an_underscore_with_no_open_bracket_stays_one_name(self):
        tokens = lex("a, _)").tokens
        names = as_java21(tokens, find_all_in_tokens(tokens))
        self.assertEqual(len(names), len(tokens))

    def test_the_brackets_around_an_underscore_are_matched(self):
        for text, expected in (
            ("f(g(1), _)", 1),
            ("(a, _)", 0),
            ("_", 0),
            ("o instanceof R<A>(_)", 1),
            ("o instanceof R(A(), _)", 1),
        ):
            with self.subTest(text=text):
                tokens = lex(text).tokens
                names = as_java21(tokens, find_all_in_tokens(tokens))
                self.assertEqual(len(names) - len(tokens), expected)
