# python-kind: test
"""The hard places of the grammar: casts, lambdas and declarations.

Each case says which tree a snippet gives, by the kinds of its nodes,
and which snippets that look the same are something else or refused.
"""

import unittest

from tests.test_syntax_walk import (
    EXPRESSION,
    FILE,
    MEMBER,
    kinds,
    of_expression,
    read,
    state,
)

REFUSED = ("not-parsed", "syntax")


class CastAgainstBrackets(unittest.TestCase):
    def test_a_name_in_brackets_before_a_sign_is_an_operator(self):
        for sign in ("-", "+"):
            with self.subTest(sign=sign):
                found = of_expression(f"(a) {sign} b")
                self.assertEqual(
                    found,
                    ["AdditiveChain", "NameExpression", "NameExpression"],
                )

    def test_a_primitive_in_brackets_before_a_sign_is_a_cast(self):
        self.assertEqual(
            of_expression("(int) - b")[:2], ["Cast", "PrimitiveType"]
        )
        self.assertEqual(of_expression("(int) + b")[0], "Cast")

    def test_a_name_in_brackets_before_an_operand_that_is_not_a_sign_is_a_cast(
        self,
    ):
        for operand in (
            "b",
            "!b",
            "~b",
            "(b)",
            '"s"',
            "1",
            "this",
            "new B()",
            "f()",
            "(c) -> d",
        ):
            with self.subTest(operand=operand):
                self.assertEqual(of_expression(f"(A) {operand}")[0], "Cast")

    def test_brackets_followed_by_a_link_are_an_expression(self):
        self.assertEqual(
            of_expression("(a).b")[:2], ["MemberChain", "NameExpression"]
        )
        self.assertEqual(
            of_expression("(a)[0]")[:2], ["MemberChain", "NameExpression"]
        )
        self.assertEqual(of_expression("(a)++")[0], "PostfixExpression")

    def test_array_generic_and_intersection_casts(self):
        for cast in (
            "(int[]) x",
            "(String[][]) x",
            "(List<String>) x",
            "(a.B<C>) x",
            "(A & B) x",
            "(A & B<C>) x",
        ):
            with self.subTest(cast=cast):
                self.assertEqual(of_expression(cast)[0], "Cast")

    def test_a_cast_of_a_lambda_and_a_cast_in_a_cast(self):
        self.assertEqual(
            of_expression("(Runnable) () -> { }")[:2], ["Cast", "ClassType"]
        )
        self.assertEqual(of_expression("(int) (long) x").count("Cast"), 2)

    def test_a_comparison_in_brackets_is_not_a_cast(self):
        found = of_expression("(a < b) + c")
        self.assertNotIn("Cast", found)
        self.assertIn("RelationalChain", found)

    def test_a_cast_that_is_not_closed_is_refused(self):
        for text in ("(int x", "(A & ) x", "(int)", "(A &) x"):
            with self.subTest(text=text):
                self.assertEqual(state(text, EXPRESSION), REFUSED)


class LambdaAgainstBrackets(unittest.TestCase):
    def test_each_form_of_lambda(self):
        for text in (
            "a -> b",
            "(a) -> b",
            "(a, b) -> b",
            "() -> b",
            "(int a) -> b",
            "(final int a, var b) -> b",
            "(int... a) -> b",
            "(@A int a) -> b",
            "(a b) -> b",
            "a -> { }",
            "(A<B> a, int[] c) -> 1",
        ):
            with self.subTest(text=text):
                self.assertEqual(of_expression(text)[0], "Lambda")

    def test_the_same_brackets_without_an_arrow_are_not_a_lambda(self):
        for text in ("(a)", "(a) + b", "(a) ? b : c", "(a).b"):
            with self.subTest(text=text):
                self.assertNotIn("Lambda", of_expression(text))

    def test_brackets_with_a_list_and_no_arrow_are_refused(self):
        for text in ("(a, b)", "()", "(a,) -> b", "(int a, b) -> c"):
            with self.subTest(text=text):
                self.assertEqual(state(text, EXPRESSION), REFUSED)

    def test_a_lambda_is_an_argument_a_conditional_branch_and_a_return_value(
        self,
    ):
        self.assertIn("Lambda", of_expression("f(a -> b, (c) -> d)"))
        self.assertEqual(
            of_expression("x ? a -> 1 : b -> 2").count("Lambda"), 2
        )
        self.assertEqual(
            kinds("return () -> 1;")[:2], ["ReturnStatement", "Lambda"]
        )

    def test_a_lambda_is_not_an_operand(self):
        for text in (
            "a -> b + c -> d",
            "1 + a -> b",
            "a -> b.c(d -> e) -> f",
            "x == a -> b",
        ):
            with self.subTest(text=text):
                self.assertEqual(state(text, EXPRESSION), REFUSED)


class DeclarationAgainstExpression(unittest.TestCase):
    def test_declarations(self):
        for text in (
            "a < b > c;",
            "a<b>.c d;",
            "a.b.c d;",
            "a[] b;",
            "a b = c;",
            "Map<A, B> d;",
            "a<b>[] c;",
            "a<b<c>> d;",
            "var x = 1;",
            "final a b;",
            "@A a b;",
            "int[] x = { 1 };",
        ):
            with self.subTest(text=text):
                self.assertIn(
                    kinds(text)[0], ("LocalVariableStatement", "Modifiers")
                )

    def test_a_less_than_chain_is_a_declaration_when_a_name_follows(self):
        found = kinds("a < b > c;")
        self.assertEqual(found[0], "LocalVariableStatement")
        self.assertEqual(found[1:3], ["ClassType", "TypeSegment"])
        self.assertEqual(found[-1], "VariableDeclarator")

    def test_the_same_tokens_in_an_expression_are_a_comparison(self):
        found = of_expression("a < b > c")
        self.assertEqual(
            found,
            [
                "RelationalChain",
                "NameExpression",
                "NameExpression",
                "NameExpression",
            ],
        )
        self.assertNotIn("LocalVariableStatement", found)

    def test_expression_statements(self):
        for text, first in (
            ("a.b.c();", "CallLink"),
            ("a[1] = 2;", "Assignment"),
            ("a++;", "PostfixExpression"),
            ("a = b < c;", "Assignment"),
            ("int.class.getName();", "MemberChain"),
            ("f(a < b, c > d);", "UnqualifiedCall"),
            ("new A();", "ClassCreation"),
            ("a.b = c;", "Assignment"),
        ):
            with self.subTest(text=text):
                found = kinds(text)
                self.assertEqual(found[0], "ExpressionStatement")
                self.assertIn(first, found)
                self.assertNotIn("LocalVariableStatement", found)

    def test_a_comparison_alone_is_not_a_statement(self):
        for text in (
            "a < b;",
            "a < b > c > d;",
            "a + b;",
            "a;",
            "1;",
            "(a);",
            "a < b >> c;",
        ):
            with self.subTest(text=text):
                self.assertEqual(state(text), REFUSED)

    def test_a_call_with_two_comparisons_has_two_arguments(self):
        found = kinds("f(a < b, c > d);")
        self.assertEqual(found.count("RelationalChain"), 2)

    def test_primitive_types_start_a_declaration_or_a_class_literal(self):
        self.assertEqual(kinds("int x;")[0], "LocalVariableStatement")
        self.assertEqual(kinds("int[] x;")[0], "LocalVariableStatement")
        self.assertEqual(
            kinds("int[].class.getName();")[0], "ExpressionStatement"
        )


class ContextualWords(unittest.TestCase):
    NAMES = (
        "var",
        "record",
        "sealed",
        "permits",
        "yield",
        "when",
        "non",
        "module",
        "open",
        "to",
    )

    def test_each_is_a_variable_a_field_a_method_and_a_call(self):
        for word in self.NAMES:
            with self.subTest(word=word):
                if word != "yield":
                    self.assertEqual(
                        kinds(f"int {word} = 1;")[0], "LocalVariableStatement"
                    )
                self.assertEqual(
                    kinds(f"{word} = 1;")[0], "ExpressionStatement"
                )
                self.assertEqual(
                    kinds(f"{word}.x();")[0], "ExpressionStatement"
                )
                self.assertEqual(
                    read(f"int {word};", MEMBER).types[0].__class__.__name__,
                    "ClassDecl",
                )

    def test_each_is_a_type_name_where_the_language_allows_it(self):
        allowed = {"when", "non", "module", "open", "to"}
        for word in self.NAMES:
            with self.subTest(word=word):
                expected = "parsed" if word in allowed else "not-parsed"
                self.assertEqual(
                    state(f"class {word} {{ }}", FILE)[0], expected
                )

    def test_var_is_a_type_only_as_the_whole_type_of_a_local(self):
        self.assertEqual(
            kinds("var x = 1;")[:2], ["LocalVariableStatement", "ClassType"]
        )
        self.assertEqual(kinds("var var = 1;")[0], "LocalVariableStatement")
        for text in ("var[] x = a;", "var<A> x = b;", "var.x y = c;"):
            with self.subTest(text=text):
                self.assertEqual(kinds(text)[0], "LocalVariableStatement")

    def test_record_is_a_local_record_or_a_call(self):
        self.assertEqual(
            kinds("record R(int a) { }")[0], "LocalClassStatement"
        )
        self.assertEqual(
            kinds("record(1);")[:2], ["ExpressionStatement", "UnqualifiedCall"]
        )
        self.assertEqual(
            kinds("record r = null;")[0], "LocalVariableStatement"
        )

    def test_yield_is_a_statement_in_a_switch_expression_and_a_name_elsewhere(
        self,
    ):
        self.assertIn(
            "YieldStatement", of_expression("switch (a) { default: yield 1; }")
        )
        self.assertIn(
            "YieldStatement",
            of_expression("switch (a) { default: yield (1); }"),
        )
        self.assertIn(
            "YieldStatement",
            of_expression("switch (a) { default: yield -1; }"),
        )
        self.assertEqual(
            kinds("yield = 1;")[:2], ["ExpressionStatement", "Assignment"]
        )
        self.assertEqual(kinds("yield.x = 1;")[0], "ExpressionStatement")
        self.assertEqual(
            kinds("yield();".replace("yield()", "this.yield()"))[0],
            "ExpressionStatement",
        )
        self.assertEqual(state("yield();"), REFUSED)

    def test_when_is_a_guard_after_a_pattern_and_a_name_in_a_label(self):
        guarded = of_expression("switch (a) { case B b when b.ok() -> 1; }")
        self.assertIn("TypePattern", guarded)
        self.assertIn("CallLink", guarded)
        name = of_expression("switch (a) { case when -> 1; }")
        self.assertNotIn("TypePattern", name)

    def test_sealed_and_permits_in_a_header(self):
        found = read("sealed interface I permits A, B { }", FILE).types[0]
        self.assertEqual(type(found).__name__, "InterfaceDecl")
        self.assertEqual(
            type(
                read("sealed abstract class A permits B { }", FILE).types[0]
            ).__name__,
            "ClassDecl",
        )
        self.assertEqual(state("sealed class A permits { }", FILE), REFUSED)
        self.assertEqual(state("sealed class A { } sealed", FILE), REFUSED)

    def test_non_sealed_is_one_modifier_and_a_subtraction_elsewhere(self):
        found = read("non-sealed class B extends A { }", FILE).types[0]
        self.assertEqual(type(found).__name__, "ClassDecl")
        self.assertEqual(of_expression("non - sealed")[0], "AdditiveChain")
        self.assertEqual(of_expression("non-sealed")[0], "AdditiveChain")
        self.assertEqual(state("non sealed class B { }", FILE), REFUSED)
        self.assertEqual(
            state("non-sealed interface I { }", FILE)[0], "parsed"
        )
