# python-kind: test
"""The hard places of the grammar, read through the one entry point.

Each case says which tree a snippet gives, by the kinds of its nodes,
and which snippets that look the same are something else or refused.
"""

import unittest

from tests.syntax_walk import (
    EXPRESSION,
    FILE,
    MEMBER,
    kinds,
    of_expression,
    read,
    state,
    walk,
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


class Creators(unittest.TestCase):
    def test_class_creators(self):
        for text, parts in (
            ("new A()", ["ClassCreation", "ClassType"]),
            ("new A<B>()", ["ClassCreation", "ClassType"]),
            ("new A<>()", ["ClassCreation", "ClassType"]),
            ("new a.B<C>.D()", ["ClassCreation"]),
            ("new <T> A()", ["ClassCreation"]),
            ("new A() { }", ["ClassCreation"]),
            ("a.new B()", ["MemberChain"]),
            ("a.new <T> B() { }", ["MemberChain"]),
        ):
            with self.subTest(text=text):
                self.assertEqual(of_expression(text)[: len(parts)], parts)

    def test_array_creators(self):
        for text, sizes, dimensions in (
            ("new int[2]", 1, 1),
            ("new int[2][3][]", 2, 3),
            ("new List<?>[2]", 1, 1),
            ("new a.B[2][]", 1, 2),
            ("new int[]{1}", 0, 1),
            ("new int[][]{{1}, {2}}", 0, 2),
            ("new @A int @B [2]", 1, 1),
        ):
            with self.subTest(text=text):
                found = read(text, EXPRESSION)
                creation = next(
                    node
                    for node in walk(found)
                    if type(node).__name__ == "ArrayCreation"
                )
                self.assertEqual(
                    (len(creation.sizes), creation.dimensions),
                    (sizes, dimensions),
                )

    def test_a_creator_is_followed_by_links(self):
        self.assertEqual(
            of_expression("new int[2].length")[:2],
            ["MemberChain", "ArrayCreation"],
        )
        self.assertEqual(
            of_expression("new int[]{1}[0]")[:2],
            ["MemberChain", "ArrayCreation"],
        )
        self.assertEqual(
            of_expression("new A().b().c")[:2],
            ["MemberChain", "ClassCreation"],
        )

    def test_creators_that_are_refused(self):
        for text in (
            "new int()",
            "new int[]",
            "new int[] 1",
            "new int[1]{1}",
            "new int[][2]",
            "new A[1] {",
            "new <T> int[1]",
            "new A<int>()",
            "new",
            "new A",
            "new int[1] [",
            "new A<>[1]",
            "new A<>[]{ }",
            "new A<>[1][2]",
        ):
            with self.subTest(text=text):
                self.assertEqual(state(text, EXPRESSION), REFUSED)


class ClosingBrackets(unittest.TestCase):
    def test_nested_generics_close_with_adjacent_signs(self):
        for text in (
            "List<List<A>> x;",
            "List<List<List<A>>> x;",
            "Map<A, List<B>>x;",
            "List<List<A> > x;",
            "List<List<A>>[] x;",
            "a.B<C<D>>.E<F> x;",
        ):
            with self.subTest(text=text):
                self.assertEqual(kinds(text)[0], "LocalVariableStatement")

    def test_the_same_signs_in_an_expression_are_a_shift(self):
        self.assertEqual(of_expression("a >> b")[0], "ShiftChain")
        self.assertEqual(of_expression("a >>> b")[0], "ShiftChain")
        self.assertEqual(
            of_expression("a >> b >>> c").count("NameExpression"), 3
        )
        self.assertEqual(
            kinds("a >>= 1;")[:2], ["ExpressionStatement", "Assignment"]
        )
        self.assertEqual(
            kinds("a >>>= 1;")[:2], ["ExpressionStatement", "Assignment"]
        )

    def test_signs_with_a_gap_are_not_a_shift(self):
        for text in ("a > > b", "a > >> b", "a >> > b"):
            with self.subTest(text=text):
                self.assertEqual(state(text, EXPRESSION), REFUSED)
        self.assertEqual(of_expression("a > b >= c")[0], "RelationalChain")

    def test_a_shift_never_closes_a_list_of_arguments_that_is_not_open(self):
        for text in (
            "List<A>> x;",
            "List<A x;",
            "List<<A>> x;",
            "List<A>>> >x;",
        ):
            with self.subTest(text=text):
                self.assertEqual(state(text), REFUSED)


class ConstructorCalls(unittest.TestCase):
    def test_this_and_super_calls(self):
        for text in (
            "this(1);",
            "super();",
            "this();",
            "<T> this();",
            "a.super();",
            "a.b().super(1);",
            "<T> super(x);",
        ):
            with self.subTest(text=text):
                found = kinds(f"A() {{ {text} }}", MEMBER, "ConstructorDecl")
                self.assertIn("ConstructorCall", found)

    def test_a_call_to_a_method_called_this_is_not_one(self):
        found = kinds(
            "A() { this.f(); super.f(); }", MEMBER, "ConstructorDecl"
        )
        self.assertNotIn("ConstructorCall", found)
        self.assertIn("ThisExpression", found)

    def test_a_constructor_call_in_a_method_or_after_a_link_is_refused(self):
        for text in (
            "void f() { this(1); }",
            "void f() { super(); }",
            "void f() { this(1, }",
        ):
            with self.subTest(text=text):
                self.assertEqual(state(text, MEMBER)[0], "not-parsed")


class Labels(unittest.TestCase):
    def test_labelled_statements(self):
        self.assertEqual(
            kinds("a: b();")[:2], ["LabeledStatement", "ExpressionStatement"]
        )
        self.assertEqual(kinds("a: b: c();").count("LabeledStatement"), 2)
        self.assertEqual(
            kinds("a: while (x) break a;")[:2],
            ["LabeledStatement", "WhileStatement"],
        )
        self.assertEqual(
            kinds("a: { continue a; }")[:2], ["LabeledStatement", "Block"]
        )

    def test_a_label_with_a_contextual_word(self):
        for word in ("record", "var", "sealed", "permits", "when"):
            with self.subTest(word=word):
                self.assertEqual(kinds(f"{word}: x();")[0], "LabeledStatement")

    def test_a_name_and_a_colon_in_a_conditional_or_a_case_is_not_a_label(
        self,
    ):
        self.assertEqual(
            kinds("x = a ? b : c;")[:2], ["ExpressionStatement", "Assignment"]
        )
        self.assertNotIn(
            "LabeledStatement", kinds("switch (a) { case B: c(); }")
        )
        self.assertNotIn("LabeledStatement", kinds("for (A a : b) { }"))

    def test_a_label_before_a_declaration_is_refused(self):
        for text in ("a: int b;", "a: class B { }", "a:", "a: }"):
            with self.subTest(text=text):
                self.assertEqual(state(text)[0], "not-parsed")


class CaseLabels(unittest.TestCase):
    def test_each_form_of_label(self):
        for text, expect in (
            ("case A a -> 1;", "TypePattern"),
            ("case A(int x) -> 1;", "RecordPattern"),
            ("case A(B(var y), int z) -> 1;", "RecordPattern"),
            ("case null -> 1;", "Literal"),
            ("case 1, 2 -> 1;", "Literal"),
            ("case a.B -> 1;", "MemberChain"),
            ("case B b when b.ok() && c -> 1;", "AndChain"),
            ("case final B b -> 1;", "TypePattern"),
        ):
            with self.subTest(text=text):
                self.assertIn(
                    expect, of_expression(f"switch (a) {{ {text} }}")
                )

    def test_default_and_null_default(self):
        for text in (
            "default -> 1;",
            "case null, default -> 1;",
            "case null -> 1; default -> 2;",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    of_expression(f"switch (a) {{ {text} }}")[0],
                    "SwitchExpression",
                )
        for text in (
            "default: ;",
            "case A a: break; default: break;",
            "case null, default: break;",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    kinds(f"switch (a) {{ {text} }}")[0], "SwitchStatement"
                )

    def test_parenthesised_patterns_are_gone_in_java_21(self):
        for text in (
            "case (A a) -> 1;",
            "case A a when (b) -> 1;".replace("(b)", "()"),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    state(f"switch (a) {{ {text} }}", EXPRESSION), REFUSED
                )

    def test_a_guard_belongs_to_a_pattern_only(self):
        self.assertEqual(
            state("switch (a) { case 1 when b -> 1; }", EXPRESSION), REFUSED
        )
        self.assertEqual(
            state("switch (a) { default when b -> 1; }", EXPRESSION), REFUSED
        )

    def test_a_rule_and_a_group_may_not_mix(self):
        self.assertEqual(
            state("switch (a) { case 1 -> 1; case 2: break; }"), REFUSED
        )

    def test_an_arrow_in_a_guard_belongs_to_a_lambda_only_inside_brackets(
        self,
    ):
        found = of_expression("switch (a) { case B b when f(c -> d) -> 1; }")
        self.assertEqual(found.count("Lambda"), 1)


class TypeAnnotations(unittest.TestCase):
    def test_annotations_in_a_type(self):
        for text in (
            "@A String x;",
            "List<@A String> x;",
            "@A int[] x;",
            "a.@A B x;",
            "List<@A ? extends @B C> x;",
            "@A a.B x;",
        ):
            with self.subTest(text=text):
                self.assertEqual(kinds(text)[0], "LocalVariableStatement")
                self.assertIn("Annotation", kinds(text))

    def test_an_annotation_on_a_dimension_is_read_and_kept_out_of_the_tree(
        self,
    ):
        self.assertEqual(
            kinds("String @A [] @B [] x;")[:2],
            ["LocalVariableStatement", "ArrayType"],
        )
        self.assertEqual(state("String @A x;"), REFUSED)

    def test_annotations_in_expressions_and_headers(self):
        self.assertIn("Annotation", of_expression("(@A String) x"))
        self.assertIn("Annotation", of_expression("new @A B()"))
        self.assertIn("Annotation", of_expression("a instanceof @A B b"))
        self.assertIn("Annotation", of_expression("@A String[]::new"))
        self.assertIn(
            "Annotation", kinds("class B<@A T> { }", FILE, "CompilationUnit")
        )
        self.assertIn(
            "Annotation", kinds("void f(@A B this) { }", MEMBER, "ClassDecl")
        )

    def test_an_annotation_before_a_statement_start_is_a_declaration(self):
        self.assertEqual(kinds("@A int x = 1;")[0], "LocalVariableStatement")
        self.assertEqual(state("@A x();"), REFUSED)

    def test_an_annotation_with_nothing_after_it_is_refused(self):
        for text in ("@ String x;", "List<@A> x;", "String @A x;", "@A();"):
            with self.subTest(text=text):
                self.assertEqual(state(text)[0], "not-parsed")
