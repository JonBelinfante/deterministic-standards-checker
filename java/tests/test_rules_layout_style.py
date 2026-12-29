# python-kind: test
"""Tests of the rules in rules/layout_style.py (JAV-LAY-007 to 011)."""

import unittest

from javacheck.rules import layout_style as rules
from javacheck.sources import Source
from javacheck.syntax import parse

HEAD = "// java-kind: library\n\npackage com.example;\n\n"


def found(rule_class, text, head=HEAD):
    """Give the (line, column) of each finding of a rule on a file.

    Args:
        rule_class: The rule class.
        text: The text.
        head: The head.

    Returns:
        The result.
    """
    data = (head + text).encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    outcome = rule_class().check(source)
    return [(item.line, item.column) for item in outcome.findings]


def in_method(statements, rule_class):
    """Give the in method.

    Args:
        statements: The statements.
        rule_class: The rule class.

    Returns:
        The result.
    """
    body = f"class A {{\n    void f() {{\n{statements}\n    }}\n}}\n"
    return found(rule_class, body)


class TheLay007Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(rules.Lay007, rules.RULES)

    def test_an_escape_before_the_first_token_fails(self):
        text = "// \\u0041\nclass A { }\n"
        self.assertEqual(
            found(rules.Lay007, text, "// java-kind: library\n"), [(2, 4)]
        )

    def test_an_escape_that_makes_the_closing_quote_fails(self):
        text = 'class A { String s = "ab\\u0022; }\n'
        self.assertEqual(len(found(rules.Lay007, text)), 1)

    def test_an_escape_that_makes_the_opening_quote_fails(self):
        text = 'class A { String s = \\u0022ab"; }\n'
        self.assertEqual(len(found(rules.Lay007, text)), 1)

    def test_an_escape_in_a_literal_after_a_comment_passes(self):
        text = (
            "class A { String s = /* c */ \"\\u0041\"; char c = '\\u0041'; }\n"
        )
        self.assertEqual(found(rules.Lay007, text), [])

    def test_a_file_with_no_escape_is_applicable_and_clean(self):
        data = (HEAD + "class A { }\n").encode("utf-8")
        source = Source("A.java", data, parse.parse(data))
        outcome = rules.Lay007().check(source)
        self.assertTrue(outcome.applicable)
        self.assertEqual(outcome.findings, ())

    def test_each_escape_of_an_identifier_is_a_finding(self):
        text = "class A { int a\\u0062\\u0063 = 1; }\n"
        self.assertEqual(len(found(rules.Lay007, text)), 2)


class TheLay008Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(rules.Lay008, rules.RULES)

    def test_statements_on_their_own_lines_pass(self):
        self.assertEqual(
            in_method("        a();\n        b();", rules.Lay008), []
        )

    def test_a_statement_after_a_multi_line_text_block_fails(self):
        text = '        String s = """\n            x\n            """; b();'
        self.assertEqual(len(in_method(text, rules.Lay008)), 1)

    def test_a_braceless_body_is_no_second_statement(self):
        self.assertEqual(
            in_method("        if (x) a(); else b();", rules.Lay008), []
        )

    def test_a_statement_after_a_braceless_statement_fails(self):
        self.assertEqual(
            in_method("        while (x) a(); b();", rules.Lay008), [(7, 24)]
        )

    def test_one_finding_for_a_line_across_nested_blocks(self):
        text = "        if (x) { a(); b(); } c();"
        self.assertEqual(in_method(text, rules.Lay008), [(7, 18)])

    def test_a_nested_method_is_judged_once_with_its_outer_method(self):
        text = (
            "        Object o = new Object() {\n"
            "            void g() { a(); b(); }\n"
            "        };"
        )
        self.assertEqual(in_method(text, rules.Lay008), [(8, 24)])

    def test_a_lambda_in_a_field_is_judged(self):
        text = "class A {\n    Runnable r = () -> { a(); b(); };\n}\n"
        self.assertEqual(found(rules.Lay008, text), [(6, 26)])

    def test_an_initialiser_is_judged(self):
        text = "class A {\n    static { a(); }\n}\n"
        self.assertEqual(found(rules.Lay008, text), [(6, 14)])

    def test_a_colon_switch_expression_is_judged(self):
        text = (
            "        int v = switch (k) { case 1: a(); yield 1;\n"
            "            default: yield 2; };"
        )
        self.assertEqual(len(in_method(text, rules.Lay008)), 1)

    def test_colon_cases_on_their_own_lines_pass(self):
        text = (
            "        switch (k) {\n"
            "            case 1: a();\n"
            "            case 2: b();\n"
            "        }"
        )
        self.assertEqual(in_method(text, rules.Lay008), [])

    def test_a_case_that_ends_on_the_line_of_the_next_case_fails(self):
        text = (
            "        switch (k) {\n"
            "            case 1: a(); case 2: b();\n"
            "        }"
        )
        self.assertEqual(in_method(text, rules.Lay008), [(8, 34)])

    def test_an_arrow_switch_judges_only_its_blocks(self):
        text = (
            "        switch (k) {\n"
            "            case 1 -> a(); case 2 -> b();\n"
            "        }"
        )
        self.assertEqual(in_method(text, rules.Lay008), [])

    def test_a_file_with_no_body_is_not_applicable(self):
        data = (HEAD + "class A { int x; }\n").encode("utf-8")
        source = Source("A.java", data, parse.parse(data))
        self.assertFalse(rules.Lay008().check(source).applicable)


class TheLay009Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(rules.Lay009, rules.RULES)

    def test_one_variable_each_passes(self):
        self.assertEqual(
            in_method("        int a;\n        int b;", rules.Lay009), []
        )

    def test_two_locals_fail_at_the_second_name(self):
        self.assertEqual(
            in_method("        int a, b;", rules.Lay009), [(7, 16)]
        )

    def test_two_fields_fail(self):
        self.assertEqual(
            found(rules.Lay009, "class A {\n    int a, b;\n}\n"), [(6, 12)]
        )

    def test_a_for_header_of_two_passes(self):
        text = "        for (int i = 0, j = 0; i < j; i++) { }"
        self.assertEqual(in_method(text, rules.Lay009), [])

    def test_a_declaration_in_a_for_body_fails(self):
        text = "        for (;;) {\n            int a, b;\n        }"
        self.assertEqual(len(in_method(text, rules.Lay009)), 1)

    def test_a_declaration_after_a_for_statement_fails(self):
        text = "        for (;;) { }\n        int a, b;"
        self.assertEqual(len(in_method(text, rules.Lay009)), 1)


class TheLay010Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(rules.Lay010, rules.RULES)

    def test_a_lower_case_suffix_fails_at_the_literal(self):
        self.assertEqual(
            in_method("        long a = 12l;", rules.Lay010), [(7, 18)]
        )

    def test_an_upper_case_suffix_passes(self):
        self.assertEqual(in_method("        long a = 12L;", rules.Lay010), [])

    def test_a_hex_literal_with_letter_digits_and_suffix_fails(self):
        self.assertEqual(
            len(in_method("        long a = 0xdefl;", rules.Lay010)), 1
        )

    def test_an_escaped_suffix_is_read_from_the_raw_text(self):
        text = "        long a = 1\\u006c;"
        self.assertEqual(in_method(text, rules.Lay010), [])

    def test_a_negative_literal_fails_at_the_digits(self):
        self.assertEqual(
            in_method("        long a = -3l;", rules.Lay010), [(7, 19)]
        )

    def test_a_string_literal_is_not_judged(self):
        self.assertEqual(
            in_method('        String a = "1l";', rules.Lay010), []
        )


class TheLay011Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(rules.Lay011, rules.RULES)

    def test_a_declaration_with_no_modifier_passes(self):
        self.assertEqual(found(rules.Lay011, "class A { int x; }\n"), [])

    def test_the_order_of_the_list_passes_on_every_kind(self):
        text = (
            "public abstract static sealed class A permits B { }\n"
            "final class B { private static final transient volatile int x;\n"
            "    public static synchronized native strictfp void f();\n"
            "    protected A() { } }\n"
        )
        self.assertEqual(found(rules.Lay011, text), [])

    def test_a_constructor_out_of_order_fails_at_the_later_word(self):
        text = "class A { static public A() { } }\n"
        self.assertEqual(len(found(rules.Lay011, text)), 1)

    def test_a_record_out_of_order_fails(self):
        text = "final public record R(int a) { }\n"
        self.assertEqual(found(rules.Lay011, text), [(5, 7)])

    def test_non_sealed_after_final_is_in_order_but_before_sealed_fails(self):
        text = (
            "sealed interface S permits T { }\n"
            "non-sealed abstract class T implements S { }\n"
        )
        self.assertEqual(found(rules.Lay011, text), [(6, 12)])

    def test_a_default_method_passes_after_public(self):
        text = "interface I { public default void f() { } }\n"
        self.assertEqual(found(rules.Lay011, text), [])
