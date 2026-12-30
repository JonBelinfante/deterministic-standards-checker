# python-kind: test
"""The grammar of enums, records, annotation types and members."""

import unittest

from javacheck.syntax import tree_decls, tree_exprs, tree_types
from javacheck.syntax.lexer import lex
from tests.test_syntax_grammar_declarations import names
from tests.test_units import member, only, refused, refused_member


class Enums(unittest.TestCase):
    def test_empty_forms(self):
        for text in (
            "enum A { }",
            "enum A { ; }",
            "enum A { , }",
            "enum A { , ; }",
        ):
            with self.subTest(text=text):
                found = only(text)
                self.assertEqual((found.constants, found.members), ((), ()))

    def test_constants_in_each_form(self):
        found = only(
            "enum A { B, C(1, 2), D { void f() { } }, E(3) { }, @F G, }"
        )
        self.assertEqual(len(found.constants), 5)
        plain, with_arguments, with_body, with_both, annotated = (
            found.constants
        )
        self.assertEqual((plain.arguments, plain.members), (None, None))
        self.assertEqual(len(with_arguments.arguments), 2)
        self.assertEqual(
            (with_body.arguments, len(with_body.members)), (None, 1)
        )
        self.assertEqual(
            (len(with_both.arguments), with_both.members), (1, ())
        )
        self.assertEqual(len(annotated.annotations), 1)
        self.assertEqual((plain.first, plain.last, plain.name), (3, 3, 3))
        self.assertEqual(
            (annotated.first, annotated.last),
            (annotated.annotations[0].first, annotated.name),
        )

    def test_constants_then_members(self):
        found = only(
            "enum A implements B, C { X, Y; private int n; A() { "
            "} void f() { } static { } }"
        )
        self.assertEqual(len(found.implements), 2)
        self.assertEqual(len(found.constants), 2)
        self.assertEqual(
            names(found.members),
            ["FieldDecl", "ConstructorDecl", "MethodDecl", "Initializer"],
        )
        self.assertEqual(
            (found.first, found.last),
            (
                0,
                len(
                    lex(
                        "enum A implements B, C { X, Y; private "
                        "int n; A() { } void f() { } static { } }"
                    ).tokens
                )
                - 1,
            ),
        )

    def test_members_only_after_a_semicolon(self):
        for text in (
            "enum A { int x; }",
            "enum A { B C }",
            "enum A { B,, C }",
            "enum A { B; C }",
            "enum A { ,, }",
            "enum A { 1 }",
            "enum A extends B { }",
            "enum A<T> { }",
            "enum A { B(1 }",
            "enum A { B { }",
            "enum A { B",
            "enum A {",
        ):
            with self.subTest(text=text):
                refused(text)


class Records(unittest.TestCase):
    def test_components(self):
        found = only(
            "record A(int x, @B String y, List<C> z, int... w) "
            "implements D, E { }"
        )
        self.assertIsInstance(found, tree_decls.RecordDecl)
        self.assertEqual(len(found.components), 4)
        first, second, _, last = found.components
        self.assertEqual(
            (first.modifiers, first.first, first.last, first.name),
            (None, 3, 4, 4),
        )
        self.assertEqual(
            (
                len(second.modifiers.annotations),
                second.modifiers.first,
                second.modifiers.last,
            ),
            (1, 6, 7),
        )
        self.assertTrue(last.is_varargs)
        self.assertFalse(first.is_varargs)
        self.assertEqual(len(found.implements), 2)

    def test_no_components_and_type_parameters(self):
        found = only("record A<T, U>() { }")
        self.assertEqual(
            (found.components, len(found.type_parameters)), ((), 2)
        )

    def test_the_word_record_as_a_name(self):
        found = only(
            "class A { record r; int record; void f() { record = 1; } }"
        )
        self.assertEqual(len(found.members), 3)

    def test_the_compact_constructor(self):
        found = only(
            "record A(int x) { A { if (x < 0) throw new B(); } public A { } }"
        )
        first, second = found.members
        self.assertIsInstance(first, tree_decls.CompactConstructorDecl)
        self.assertEqual(first.name, 7)
        self.assertEqual(second.modifiers.words, (first.last + 1,))
        self.assertEqual(second.first, first.last + 1)

    def test_a_canonical_constructor_and_members(self):
        found = only(
            "record A(int x) { A(int x) { this.x = x; } static "
            "int y; int f() { return x; } }"
        )
        self.assertEqual(
            names(found.members),
            ["ConstructorDecl", "FieldDecl", "MethodDecl"],
        )

    def test_what_is_refused(self):
        for text in (
            "record A { }",
            "record A() ",
            "record A(int x,) { }",
            "record A(int... x, int y) { }",
            "record A(final int x) { }",
            "record A(int x[]) { }",
            "record A(x) { }",
            "record A(@B) { }",
            "record A(int x) extends B { }",
            "record A(int x) { int y; { } }",
            "record A(int x) { B { } }",
            "record A(int x) { A<T> { } }",
            "record A(int) { }",
            "record A(this) { }",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_static_initialiser_is_allowed(self):
        found = only("record A() { static { } }")
        self.assertTrue(found.members[0].is_static)


class AnnotationTypes(unittest.TestCase):
    def test_elements(self):
        found = only(
            '@interface A { int a(); String b() default "x"; int[] c() default'
            " {1, 2}; "
            "B d() default @B; int e = 1; class F { } int g()[]; }"
        )
        self.assertIsInstance(found, tree_decls.AnnotationTypeDecl)
        plain, literal, array, annotation, field, nested, dimensioned = (
            found.members
        )
        self.assertIsNone(plain.default_value)
        self.assertIsInstance(literal.default_value, tree_exprs.Literal)
        self.assertIsInstance(array.default_value, tree_types.ElementArray)
        self.assertIsInstance(annotation.default_value, tree_types.Annotation)
        self.assertEqual(names((field, nested)), ["FieldDecl", "ClassDecl"])
        self.assertEqual(dimensioned.dimensions, 1)
        self.assertEqual(
            (
                plain.parameters,
                plain.throws,
                plain.body,
                plain.type_parameters,
            ),
            ((), (), None, ()),
        )

    def test_the_span_and_name(self):
        found = only("public @interface A { }")
        self.assertEqual((found.first, found.last, found.name), (0, 5, 3))

    def test_what_is_refused(self):
        for text in (
            "@interface A { int a(int b); }",
            "@interface A { int a() { } }",
            "@interface A { <T> int a(); }",
            "@interface A { int a() throws B; }",
            "@interface A { int a() default; }",
            "@interface A { A() { } }",
            "@interface A { { } }",
            "@interface A<T> { }",
            "@interface A extends B { }",
            "@interface { }",
            "@ interface A",
            "@interface A { int a() default 1 }",
            "@interface var { }",
        ):
            with self.subTest(text=text):
                refused(text)


class Fields(unittest.TestCase):
    def test_one_and_many(self):
        found = member("int a, b[] = {1}, c = 2;")
        self.assertIsInstance(found, tree_decls.FieldDecl)
        self.assertEqual((found.first, found.last), (1, 15))
        self.assertEqual(
            [declarator.dimensions for declarator in found.declarators],
            [0, 1, 0],
        )
        self.assertIsNone(found.modifiers)

    def test_types(self):
        for text in (
            "List<String> x;",
            "a.B.C x;",
            "int[][] x;",
            "@A int x;",
            "Map.Entry<K, V>[] x = null;",
        ):
            with self.subTest(text=text):
                self.assertIsInstance(member(text), tree_decls.FieldDecl)

    def test_what_is_refused(self):
        for text in (
            "int x",
            "int;",
            "void x;",
            "int x = ;",
            "int x,;",
            "int 1;",
            "int x y;",
            "<T> int x;",
            "final;",
            "int x[;",
        ):
            with self.subTest(text=text):
                refused_member(text)


class Methods(unittest.TestCase):
    def test_the_smallest(self):
        found = member("void f() { }")
        self.assertIsInstance(found, tree_decls.MethodDecl)
        self.assertEqual((found.first, found.last, found.name), (1, 6, 2))
        self.assertEqual(
            (found.parameters, found.dimensions, found.throws), ((), 0, ())
        )
        self.assertEqual(found.body.first, 5)
        self.assertIsNone(found.default_value)

    def test_a_full_method(self):
        found = member(
            "public static <T extends B> List<T> f(final int a, "
            "String... b)[] throws C, D { return null; }"
        )
        self.assertEqual(len(found.type_parameters), 1)
        self.assertEqual(len(found.parameters), 2)
        self.assertTrue(found.parameters[1].is_varargs)
        self.assertEqual(found.dimensions, 1)
        self.assertEqual(len(found.throws), 2)
        self.assertIsNotNone(found.body)

    def test_without_a_body(self):
        found = member("abstract int f();")
        self.assertIsNone(found.body)
        self.assertEqual(found.last, 6)

    def test_parameters(self):
        found = member(
            "void f(int a, @B final List<C> b, int c[], int "
            "d[][], String... e) { }"
        )
        self.assertEqual(
            [parameter.dimensions for parameter in found.parameters],
            [0, 0, 1, 2, 0],
        )
        self.assertEqual(
            (found.parameters[0].first, found.parameters[0].last), (4, 5)
        )
        self.assertEqual(len(found.parameters[1].modifiers.annotations), 1)
        self.assertEqual(found.parameters[1].modifiers.words, (9,))

    def test_annotated_varargs(self):
        found = member("void f(String @A ... a) { }")
        self.assertTrue(found.parameters[0].is_varargs)
        self.assertEqual(found.parameters[0].last, 8)

    def test_receiver_parameters(self):
        found = member("void f(A this, int x) { }")
        self.assertEqual(len(found.parameters), 2)
        self.assertEqual(
            (
                found.parameters[0].name,
                found.parameters[0].first,
                found.parameters[0].last,
            ),
            (5, 4, 5),
        )
        found = member("void f(@B A this) { }")
        self.assertEqual(len(found.parameters), 1)
        found = member("void f(B.C A.this, int x) { }")
        self.assertEqual(
            (
                found.parameters[0].first,
                found.parameters[0].name,
                found.parameters[0].last,
            ),
            (4, 9, 9),
        )

    def test_a_receiver_only_comes_first(self):
        refused_member("void f(int x, A this) { }")
        refused_member("void f(A... this) { }")

    def test_what_is_refused(self):
        for text in (
            "void f(",
            "void f() ",
            "void f() { ",
            "void f(int) { }",
            "void f(,) { }",
            "void f(int a,) { }",
            "void f(int a b) { }",
            "void f(int... a, int b) { }",
            "void f(String @A a) { }",
            "void f() throws { }",
            "void f() throws int { }",
            "void f() throws B, { }",
            "void () { }",
            "int () { }",
            "void f() = 1;",
            "void f(int this) { }",
            "void f(A.this) { }",
            "<T> void f<U>() { }",
            "<> void f() { }",
            "void f() { } {",
            "f();",
            "void f(final) { }",
        ):
            with self.subTest(text=text):
                refused_member(text)

    def test_generic_methods(self):
        found = member("<T, U extends Comparable<U>> T f() { return null; }")
        self.assertEqual(len(found.type_parameters), 2)
        self.assertEqual(found.first, 1)

    def test_statements_in_the_body_are_the_statement_grammar(self):
        found = member("void f() { int x = 1; if (x > 0) { x++; } else x--; }")
        self.assertEqual(len(found.body.statements), 2)
