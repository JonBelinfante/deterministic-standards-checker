# python-kind: test
"""The grammar of statements, blocks and local declarations."""

import contextlib
import unittest

from javacheck.syntax import tree_decls, tree_exprs, tree_stmts, tree_types
from javacheck.syntax.cursor import RefusalError
from tests.test_statements import grammar, read, refused


def stmt(text):
    """Read a text as one statement.

    Args:
        text: The Java statement.

    Returns:
        The tree of the statement.
    """
    return read(text, "parse_statement")


class Blocks(unittest.TestCase):
    def test_empty_and_nested(self):
        found = read("{ }")
        self.assertEqual(
            (found.first, found.last, found.statements), (0, 1, ())
        )
        found = read("{ { } ; a(); }")
        self.assertEqual(
            [type(statement).__name__ for statement in found.statements],
            ["Block", "EmptyStatement", "ExpressionStatement"],
        )

    def test_unclosed_and_stray(self):
        for text in ("{", "{ a();", "}", "{ else }"):
            with self.subTest(text=text):
                refused(text)

    def test_the_empty_statement(self):
        found = read(";")
        self.assertIsInstance(found, tree_stmts.EmptyStatement)
        self.assertEqual((found.first, found.last), (0, 0))


class Expressions(unittest.TestCase):
    def test_statement_expressions(self):
        for text in (
            "a = 1;",
            "a += b;",
            "a++;",
            "--a;",
            "f();",
            "a.b.c();",
            "new A();",
            "new A().b();",
            "a.new B();",
            "this(1);",
            "super.f();",
            "(a).f();",
            "a[0] = 1;",
            "a.b = c;",
            "x = y = z;",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_stmts.ExpressionStatement)

    def test_the_span_includes_the_semicolon(self):
        found = read("a = 1;")
        self.assertEqual((found.first, found.last), (0, 3))

    def test_what_is_not_a_statement(self):
        for text in (
            "a;",
            "a + b;",
            "1;",
            "a.b;",
            "a[0];",
            "-a;",
            "!a;",
            "(a);",
            "(int) a;",
            "x -> y;",
            "a ? b : c;",
            "a::b;",
            "a instanceof B;",
            "a.b.class;",
            "this;",
            '"s";',
        ):
            with self.subTest(text=text):
                refused(text)

    def test_missing_semicolon(self):
        refused("a()")
        refused("a() b();")


class Locals(unittest.TestCase):
    def test_one_name(self):
        found = read("int x;")
        self.assertIsInstance(found, tree_stmts.LocalVariableStatement)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertIsNone(found.modifiers)
        self.assertEqual(len(found.declarators), 1)
        self.assertIsNone(found.declarators[0].initializer)

    def test_many_names_dimensions_and_initialisers(self):
        found = read("int a = 1, b[] = {1, 2}, c[][];")
        first, second, third = found.declarators
        self.assertEqual(
            (first.dimensions, second.dimensions, third.dimensions), (0, 1, 2)
        )
        self.assertIsInstance(second.initializer, tree_exprs.ArrayInitializer)
        self.assertEqual((first.first, first.last), (1, 3))

    def test_modifiers(self):
        found = read("final int x;")
        self.assertEqual(found.modifiers.words, (0,))
        self.assertEqual((found.modifiers.first, found.modifiers.last), (0, 0))
        found = read("@A final @B(1) String s = null;")
        self.assertEqual(len(found.modifiers.annotations), 2)
        found = read("@A int x;")
        self.assertEqual(found.modifiers.words, ())

    def test_modifiers_that_a_variable_cannot_have(self):
        for text in (
            "static int x;",
            "abstract int x;",
            "strictfp int x;",
            "final static int x;",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_var(self):
        found = read("var x = 1;")
        self.assertIsInstance(found, tree_stmts.LocalVariableStatement)
        self.assertIsInstance(found.type, tree_types.ClassType)
        found = read("final var y = new A();")
        self.assertIsInstance(found, tree_stmts.LocalVariableStatement)

    def test_generic_and_array_types(self):
        for text in (
            "List<String> x;",
            "Map<A, List<B>> m = f();",
            "a.b.C<D>.E x;",
            "int[] a;",
            "String[][] s = null;",
            "List<int[]> l;",
            "@A String x;",
            "a<b>>c;".replace(">>c", "> c"),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(
                    read(text), tree_stmts.LocalVariableStatement
                )

    def test_a_declaration_against_an_expression(self):
        found = read("a < b > c;")
        self.assertIsInstance(found, tree_stmts.LocalVariableStatement)
        self.assertIsInstance(found.type, tree_types.ClassType)
        for text in ("a < b > c();", "a = b < c;", "a < b;", "a < b > c.d();"):
            with self.subTest(text=text):
                node = None
                with contextlib.suppress(RefusalError):
                    node = grammar(text).parse_block_statement()
                self.assertNotIsInstance(
                    node, tree_stmts.LocalVariableStatement, text
                )

    def test_a_declaration_with_a_shift_is_an_expression(self):
        self.assertIsInstance(
            read("a = b >> c;"), tree_stmts.ExpressionStatement
        )

    def test_a_name_followed_by_a_name_is_a_declaration(self):
        found = read("a.b.C d = e;")
        self.assertIsInstance(found, tree_stmts.LocalVariableStatement)

    def test_primitive_class_literal_calls(self):
        self.assertIsInstance(
            read("int.class.getName();"), tree_stmts.ExpressionStatement
        )
        self.assertIsInstance(
            read("int[].class.getName();"), tree_stmts.ExpressionStatement
        )

    def test_refused_forms(self):
        for text in (
            "int;",
            "int x",
            "int x =;",
            "int = 1;",
            "int x, ;",
            "final x;",
            "int 1;",
            "int x y;",
            "_ = 1;",
            "int _;",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_declaration_is_not_a_sub_statement(self):
        for text in (
            "if (a) int x;",
            "while (a) var y = 1;",
            "if (a) final int x;",
            "if (a) class C { }",
            "label: int x;",
            "for (;;) record R(int a) { }",
        ):
            with self.subTest(text=text):
                refused(text)


class ContextualWords(unittest.TestCase):
    def test_var_as_a_name(self):
        for text in (
            "var = 1;",
            "var.f();",
            "var++;",
            "var[0] = 1;",
            "var(1);",
        ):
            with self.subTest(text=text):
                self.assertIsInstance(
                    read(text), tree_stmts.ExpressionStatement
                )

    def test_var_as_a_type_of_an_array_or_generic(self):
        self.assertIsInstance(
            read("var<x> y;"), tree_stmts.LocalVariableStatement
        )

    def test_record_as_a_name(self):
        for text in ("record = 1;", "record.f();", "record(1);", "record++;"):
            with self.subTest(text=text):
                self.assertIsInstance(
                    read(text), tree_stmts.ExpressionStatement
                )
        self.assertIsInstance(
            read("record x;"), tree_stmts.LocalVariableStatement
        )
        self.assertIsInstance(
            read("record<x> y;"), tree_stmts.LocalVariableStatement
        )

    def test_yield_as_a_name(self):
        for text in (
            "yield = 1;",
            "yield += 1;",
            "yield.f();",
            "yield[0] = 1;",
            "yield++;",
            "yield--;",
            "yield();".replace("()", ".g()"),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(
                    read(text), tree_stmts.ExpressionStatement
                )

    def test_yield_as_a_statement(self):
        for text in (
            "yield 1;",
            "yield x;",
            "yield (x);",
            "yield -1;",
            "yield +1;",
            "yield !x;",
            "yield ~x;",
            "yield ++x;",
            "yield --x;",
            "yield new A();",
            "yield this;",
            "yield super.f();",
            "yield null;",
            "yield true;",
            "yield 'c';",
            'yield "s";',
            "yield 1.5;",
            "yield switch (x) { default -> 1; };",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_stmts.YieldStatement)
                self.assertEqual(found.first, 0)

    def test_yield_refused(self):
        refused("yield;")
        refused("yield 1")

    def test_other_contextual_words_as_names(self):
        for text in ("sealed = 1;", "permits.f();", "when(1);", "non = 1;"):
            with self.subTest(text=text):
                self.assertIsInstance(
                    read(text), tree_stmts.ExpressionStatement
                )

    def test_a_name_called_yield_declared_as_a_type_name_is_a_yield(self):
        self.assertIsInstance(read("yield y;"), tree_stmts.YieldStatement)


class LocalTypes(unittest.TestCase):
    def test_every_kind(self):
        for text, _ in (
            ("class C { }", "class"),
            ("interface I { }", "interface"),
            ("enum E { }", "enum"),
            ("record R(int a) { }", "record"),
            ("record R<T>(T a) { }", "record"),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_stmts.LocalClassStatement)
                self.assertIsInstance(found.declaration, tree_decls.ClassDecl)
                self.assertEqual(
                    (found.first, found.last), (0, found.declaration.last)
                )
                self.assertIsNone(found.declaration.modifiers)

    def test_modifiers_reach_the_declaration(self):
        found = read("final class C { }")
        self.assertEqual(found.declaration.modifiers.words, (0,))
        self.assertEqual(found.first, 0)
        found = read("@A abstract class C { }")
        self.assertEqual(len(found.declaration.modifiers.annotations), 1)
        self.assertEqual(len(found.declaration.modifiers.words), 1)
        found = read("static record R() { }")
        self.assertIsInstance(found, tree_stmts.LocalClassStatement)
        found = read("strictfp class C { }")
        self.assertEqual(len(found.declaration.modifiers.words), 1)

    def test_inside_a_block(self):
        found = read("{ class C { } int x; }")
        self.assertIsInstance(
            found.statements[0], tree_stmts.LocalClassStatement
        )
        self.assertIsInstance(
            found.statements[1], tree_stmts.LocalVariableStatement
        )

    def test_not_a_declaration(self):
        for text in (
            "class;",
            "enum;",
            "interface { }",
            "final;",
            "abstract;",
            "abstract int x;",
            "@interface A { }",
            "sealed class C { }",
            "public class C { }",
        ):
            with self.subTest(text=text):
                refused(text)


class Conditions(unittest.TestCase):
    def test_if_alone(self):
        found = read("if (a) b();")
        self.assertIsInstance(found, tree_stmts.IfChain)
        self.assertEqual(len(found.branches), 1)
        self.assertIsNone(found.otherwise)
        self.assertEqual((found.first, found.last), (0, 7))
        branch = found.branches[0]
        self.assertEqual((branch.first, branch.last), (0, 7))

    def test_if_else(self):
        found = read("if (a) b(); else c();")
        self.assertEqual(len(found.branches), 1)
        self.assertIsInstance(found.otherwise, tree_stmts.ExpressionStatement)
        self.assertEqual(found.last, found.otherwise.last)

    def test_else_if_chain(self):
        found = read("if (a) x(); else if (b) y(); else if (c) z(); else w();")
        self.assertEqual(len(found.branches), 3)
        self.assertEqual(
            [branch.first for branch in found.branches], [0, 9, 18]
        )
        self.assertIsNotNone(found.otherwise)
        found = read("if (a) x(); else if (b) y();")
        self.assertIsNone(found.otherwise)
        self.assertEqual(found.last, found.branches[-1].last)

    def test_dangling_else_belongs_to_the_inner_if(self):
        found = read("if (a) if (b) x(); else y();")
        self.assertIsNone(found.otherwise)
        inner = found.branches[0].body
        self.assertIsInstance(inner, tree_stmts.IfChain)
        self.assertIsNotNone(inner.otherwise)

    def test_else_with_a_block_and_an_if_in_a_block(self):
        found = read("if (a) { } else { if (b) { } }")
        self.assertIsInstance(found.otherwise, tree_stmts.Block)

    def test_refused(self):
        for text in (
            "if a b();",
            "if (a)",
            "if () b();",
            "if (a) b(); else",
            "else b();",
            "if (a) else b();",
            "if (a) b(); else else c();",
            "if (a b();",
            "if (a;",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_long_else_if_chain(self):
        count = 5000
        text = "if (a) x();" + " else if (a) x();" * (count - 1) + " else y();"
        found = read(text)
        self.assertEqual(len(found.branches), count)
        self.assertIsNotNone(found.otherwise)
        self.assertEqual(found.first, 0)

    def test_a_long_chain_is_the_same_on_the_second_run(self):
        text = "if (a) x();" + " else if (a) x();" * 999
        self.assertEqual(read(text), read(text))
