# python-kind: test
"""Tests of the rules in rules/comments.py and of syntax/snippet.py."""

import unittest

from javacheck.rules import comments
from javacheck.sources import Source
from javacheck.syntax import parse
from javacheck.syntax.snippet import reads_as_code


def run(rule, body, kind="library"):
    """Run the value.

    Args:
        rule: The rule.
        body: The body.
        kind: The kind.

    Returns:
        The result.
    """
    head = f"// java-kind: {kind}\n\n" if kind else ""
    data = f"{head}package com.example;\n{body}\n".encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    """Give the found.

    Args:
        rule: The rule.
        body: The body.
        **kwargs: The kwargs.

    Returns:
        The result.
    """
    return [
        (finding.line, finding.column)
        for finding in run(rule, body, **kwargs).findings
    ]


def method(inner):
    """Give the method.

    Args:
        inner: The inner.

    Returns:
        The result.
    """
    return f"public class A {{\n  void m() {{\n{inner}\n  }}\n}}"


class TheSnippetReader(unittest.TestCase):
    def test_statements_and_declarations_read_as_code(self):
        for text in (
            "x = 1;",
            "int x = 1;",
            "if (a) {\n b();\n}",
            "import a.b;",
            "package a;",
            "void f() { }",
            "private int x;",
            "class B { }",
        ):
            with self.subTest(text=text):
                self.assertTrue(reads_as_code(text))

    def test_other_texts_do_not(self):
        for text in (
            "",
            "x = 1",
            "if (a) {",
            "} else {",
            "a b c;",
            '"open',
            "/* open",
            "x;",
        ):
            with self.subTest(text=text):
                self.assertFalse(reads_as_code(text))

    def test_a_text_nested_too_deep_does_not_raise(self):
        self.assertFalse(reads_as_code("{" * 5000 + "}" * 5000 + ";x"))
        self.assertFalse(reads_as_code("(" * 5000 + ";"))


class TheCmt001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(comments.Cmt001, comments.RULES)

    def test_a_file_without_comments_is_applicable_and_clean(self):
        outcome = run(comments.Cmt001, "public class A { }")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_the_detail_quotes_no_value(self):
        body = method("    zq9x = 1;".replace("zq9x", "//zq9x"))
        detail = run(comments.Cmt001, body).findings[0].detail
        self.assertNotIn("zq9x", detail)

    def test_a_run_of_two_lines_is_one_finding_at_the_first(self):
        body = method("    // a = 1;\n    // b = 2;\n    c();")
        self.assertEqual(found(comments.Cmt001, body), [(6, 5)])

    def test_a_line_end_of_cr_lf_is_not_part_of_the_text(self):
        data = (
            b"// java-kind: library\r\n\r\npackage a;\r\nclass A {\r\n"
            b"  // x = 1;\r\n}\r\n"
        )
        source = Source("A.java", data, parse.parse(data))
        found_ = comments.Cmt001().check(source).findings
        self.assertEqual(
            [(finding.line, finding.column) for finding in found_], [(5, 3)]
        )

    def test_a_block_comment_in_front_of_code_is_judged(self):
        body = method("    /* a = 1; */ b();")
        self.assertEqual(found(comments.Cmt001, body), [(6, 5)])

    def test_a_trailing_block_comment_is_not_judged(self):
        body = method("    b(); /* a = 1; */")
        self.assertEqual(found(comments.Cmt001, body), [])

    def test_a_block_comment_between_line_comments_ends_the_run(self):
        body = method("    // a = 1;\n    /* b = 2; */\n    // c = 3;")
        self.assertEqual(
            found(comments.Cmt001, body), [(6, 5), (7, 5), (8, 5)]
        )

    def test_a_javadoc_comment_ends_a_run(self):
        body = (
            "public class A {\n  // a = 1;\n  /** b = 2; */\n"
            "  // c = 3;\n  int x;\n}"
        )
        self.assertEqual(found(comments.Cmt001, body), [(5, 3), (7, 3)])

    def test_a_triple_slash_line_ends_a_run(self):
        body = method("    // a = 1;\n    /// b = 2;\n    // c = 3;")
        self.assertEqual(found(comments.Cmt001, body), [(6, 5), (8, 5)])

    def test_a_run_of_a_trailing_comment_and_a_line_comment_are_apart(self):
        body = method("    b(); // a = 1;\n    // c = 3;")
        self.assertEqual(found(comments.Cmt001, body), [(7, 5)])

    def test_stars_in_every_line_of_a_block_are_stripped(self):
        body = method("    /**/\n    /*\n     * a = 1;\n     */")
        self.assertEqual(found(comments.Cmt001, body), [(7, 5)])

    def test_an_empty_comment_and_an_empty_block_are_not_code(self):
        body = method("    //\n\n    /**/\n\n    /* */")
        self.assertEqual(found(comments.Cmt001, body), [])

    def test_a_comment_in_a_file_that_does_not_parse_is_not_judged(self):
        outcome = run(comments.Cmt001, "// a = 1;\nclass {")
        self.assertFalse(outcome.applicable)

    def test_the_findings_come_in_the_order_of_the_file(self):
        body = (
            "public class A {\n  /* a = 1; */\n  // b = 2;\n"
            "  /* c = 3; */\n  int x;\n}"
        )
        self.assertEqual(
            found(comments.Cmt001, body), [(5, 3), (6, 3), (7, 3)]
        )


class TheCmt002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(comments.Cmt002, comments.RULES)

    def test_the_detail_quotes_no_value(self):
        body = method("    // TODO zq9x")
        detail = run(comments.Cmt002, body).findings[0].detail
        self.assertNotIn("zq9x", detail)

    def test_a_ticket_with_digits_in_its_letters_conforms(self):
        body = method("    // TODO(AB2C-45): a\n    // XXX(A-1): b")
        self.assertEqual(found(comments.Cmt002, body), [])

    def test_a_ticket_that_starts_with_a_digit_fails(self):
        body = method("    // TODO(2AB-45): a")
        self.assertEqual(found(comments.Cmt002, body), [(6, 8)])

    def test_a_ticket_with_no_digits_fails(self):
        body = method("    // TODO(AB-): a\n    // TODO(AB-x): b")
        self.assertEqual(found(comments.Cmt002, body), [(6, 8), (7, 8)])

    def test_a_ticket_with_no_closing_bracket_fails(self):
        body = method("    // TODO(AB-1: a\n    // TODO(AB-1")
        self.assertEqual(found(comments.Cmt002, body), [(6, 8), (7, 8)])

    def test_a_ticket_with_a_letter_after_the_hyphen_digits_fails(self):
        body = method("    // TODO(AB-1x): a")
        self.assertEqual(found(comments.Cmt002, body), [(6, 8)])

    def test_a_space_before_the_bracket_fails(self):
        body = method("    // TODO (AB-1): a")
        self.assertEqual(found(comments.Cmt002, body), [(6, 8)])

    def test_a_word_at_the_end_of_the_comment_fails(self):
        body = method("    // later TODO")
        self.assertEqual(found(comments.Cmt002, body), [(6, 14)])

    def test_a_word_touching_an_underscore_or_a_digit_is_not_a_word(self):
        body = method("    // MY_TODO TODO_X TODO2 2TODO XXXX")
        self.assertEqual(found(comments.Cmt002, body), [])

    def test_the_words_are_found_in_the_order_of_the_text(self):
        body = method("    // XXX a FIXME b TODO c")
        self.assertEqual(
            found(comments.Cmt002, body), [(6, 8), (6, 14), (6, 22)]
        )

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertFalse(run(comments.Cmt002, "// TODO\nclass {").applicable)


class TheCmt003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(comments.Cmt003, comments.RULES)

    def test_every_marker_fails(self):
        for marker in (
            "NOPMD",
            "NOSONAR",
            "CHECKSTYLE:OFF",
            "CHECKSTYLE:ON",
            "noinspection",
            "@formatter:off",
            "@formatter:on",
            "fmt:off",
            "fmt:on",
        ):
            with self.subTest(marker=marker):
                body = method(f"    // x {marker} y")
                self.assertEqual(found(comments.Cmt003, body), [(6, 5)])

    def test_the_detail_quotes_no_value(self):
        detail = (
            run(comments.Cmt003, method("    // NOSONAR")).findings[0].detail
        )
        self.assertNotIn("NOSONAR", detail)

    def test_a_marker_split_by_a_line_end_is_not_judged(self):
        body = method("    /* NO\n    SONAR */")
        self.assertEqual(found(comments.Cmt003, body), [])

    def test_a_letter_like_character_is_not_folded_to_ascii(self):
        body = method("    // NOSONAR".replace("S", "\u017f", 1))
        self.assertEqual(found(comments.Cmt003, body), [])

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        self.assertFalse(run(comments.Cmt003, "// NOPMD\nclass {").applicable)


class TheCmt004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(comments.Cmt004, comments.RULES)

    def test_a_file_without_the_annotation_is_applicable_and_clean(self):
        outcome = run(comments.Cmt004, "@Deprecated public class A { }")
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_the_detail_quotes_no_value(self):
        body = '@SuppressWarnings("zq9x") class A { }'
        detail = run(comments.Cmt004, body).findings[0].detail
        self.assertNotIn("zq9x", detail)

    def test_a_package_annotation_is_judged(self):
        data = (
            b"// java-kind: library\n\n"
            b'@SuppressWarnings("x") package com.example;\nclass A { }\n'
        )
        source = Source("A.java", data, parse.parse(data))
        found_ = comments.Cmt004().check(source).findings
        self.assertEqual(
            [(finding.line, finding.column) for finding in found_], [(3, 1)]
        )

    def test_an_annotation_in_an_annotation_value_is_judged(self):
        body = "@A(@SuppressWarnings) class A { }"
        self.assertEqual(found(comments.Cmt004, body), [(4, 4)])

    def test_a_type_use_and_a_lambda_parameter_are_judged(self):
        body = method(
            "    java.util.function.Consumer<String> c = "
            '(@SuppressWarnings("x") var s) -> { };'
        )
        self.assertEqual(len(found(comments.Cmt004, body)), 1)

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        outcome = run(comments.Cmt004, "@SuppressWarnings class {")
        self.assertFalse(outcome.applicable)
