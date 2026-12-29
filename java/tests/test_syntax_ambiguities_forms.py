# python-kind: test
"""The hard places of the grammar: creators, labels and annotations.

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
    walk,
)

REFUSED = ("not-parsed", "syntax")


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
