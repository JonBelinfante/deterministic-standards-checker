# python-kind: test
"""The grammar of a file, its types and their members."""

import random
import unittest

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.lexer import lex
from tests.units import grammar, member, only, refused, refused_member, unit


def names(found):
    """Give the names.

    Args:
        found: The found.

    Returns:
        The result.
    """
    return [type(item).__name__ for item in found]


class TheFile(unittest.TestCase):
    def test_an_empty_file(self):
        found = unit("")
        self.assertEqual((found.first, found.last), (0, -1))
        self.assertEqual(
            (found.package, found.imports, found.types, found.comments),
            (None, (), (), ()),
        )

    def test_a_file_of_comments_only(self):
        found = unit("// a\n/* b */")
        self.assertEqual(
            [
                (comment.first, comment.last, comment.comment)
                for comment in found.comments
            ],
            [(0, 0, 0), (0, 0, 1)],
        )

    def test_the_span_is_every_token(self):
        found = unit("package p; class A { }")
        self.assertEqual((found.first, found.last), (0, 6))

    def test_comments_refer_to_the_next_token(self):
        found = unit("// x\npackage p; /* y */ class A { } // z\n")
        self.assertEqual(
            [(comment.first, comment.comment) for comment in found.comments],
            [(0, 0), (3, 1), (7, 2)],
        )

    def test_a_package(self):
        found = unit("package a.b.c; class A { }")
        self.assertEqual((found.package.first, found.package.last), (0, 6))
        self.assertEqual(found.package.name.parts, (1, 3, 5))
        self.assertEqual(found.package.annotations, ())

    def test_a_package_with_annotations(self):
        found = unit("@A @B(1) package p; class C { }")
        self.assertEqual((found.package.first, found.package.last), (0, 9))
        self.assertEqual(len(found.package.annotations), 2)
        self.assertEqual(len(found.types), 1)

    def test_annotations_before_a_type_are_its_modifiers(self):
        found = unit("@A class C { }")
        self.assertIsNone(found.package)
        self.assertEqual(len(found.types[0].modifiers.annotations), 1)

    def test_imports(self):
        found = unit(
            "import a.B; import static a.C.d; import a.*; import "
            "static a.b.C.*;"
        )
        self.assertEqual(
            [
                (declaration.is_static, declaration.on_demand)
                for declaration in found.imports
            ],
            [(False, False), (True, False), (False, True), (True, True)],
        )
        self.assertEqual(
            (found.imports[0].first, found.imports[0].last), (0, 4)
        )
        self.assertEqual(len(found.imports[2].name.parts), 1)
        self.assertEqual(len(found.imports[3].name.parts), 3)

    def test_types_in_order(self):
        found = unit(
            "class A { } interface B { } enum C { } record D() { "
            "} @interface E { }"
        )
        self.assertEqual(
            names(found.types),
            [
                "ClassDecl",
                "InterfaceDecl",
                "EnumDecl",
                "RecordDecl",
                "AnnotationTypeDecl",
            ],
        )

    def test_lone_semicolons_are_dropped(self):
        found = unit("; import a.B; ; class A { } ; ;")
        self.assertEqual((len(found.imports), len(found.types)), (1, 1))

    def test_what_is_refused(self):
        for text in (
            "package p",
            "package ;",
            "package p; package q;",
            "class A { } package p;",
            "class A { } import a.B;",
            "import a.B",
            "import static;",
            "import a.*.B;",
            "import a.* ;;; class",
            "}",
            "{",
            "class",
            "class A",
            "@A",
            "@interface",
            "final;",
            "import a.B; package p;",
            "class A { } }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Newer(unittest.TestCase):
    def test_a_method_or_field_at_the_top_is_a_compact_source_file(self):
        for text in (
            "int x;",
            "A b;",
            "void f() { }",
            "static int f() { return 1; }",
            "package p; import a.B; void main() { }",
        ):
            with self.subTest(text=text):
                with self.assertRaises(RefusalError) as caught:
                    unit(text)
                self.assertEqual(caught.exception.kind, "newer")
                self.assertEqual(
                    caught.exception.at, 0 if "import" not in text else 8
                )

    def test_the_first_token_is_where_it_starts(self):
        with self.assertRaises(RefusalError) as caught:
            unit("class A { } public static void f() { }")
        self.assertEqual(
            (caught.exception.kind, caught.exception.at), ("newer", 4)
        )

    def test_other_things_at_the_top_are_a_syntax_error(self):
        for text in (
            "{ }",
            "static { }",
            "A() { }",
            "int",
            "void f(",
            "A b c;",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_import_module(self):
        with self.assertRaises(RefusalError) as caught:
            unit("package p; import module java.base;")
        self.assertEqual(
            (caught.exception.kind, caught.exception.at), ("newer", 3)
        )

    def test_a_package_called_module_is_an_ordinary_import(self):
        self.assertEqual(
            len(
                unit("import module.x.Y; import module.*; class A { }").imports
            ),
            2,
        )
        self.assertEqual(len(unit("import module;").imports), 1)

    def test_a_deep_refusal_is_not_taken_for_a_compact_file(self):
        with self.assertRaises(RefusalError) as caught:
            unit("void f() { " + "(" * 65 + "1" + ")" * 65 + "; }")
        self.assertEqual(caught.exception.kind, "nesting")


class Modules(unittest.TestCase):
    def test_a_module_declaration_is_refused_by_what_it_says(self):
        for text in (
            "module m { }",
            "open module m { }",
            "module a.b.c { requires x.y; }",
            "import a.B; @A module m { }",
            "@A open module m { }",
        ):
            with self.subTest(text=text):
                refused(self, text, "module")

    def test_what_looks_like_one_is_not(self):
        for text in (
            "module m;",
            "module { }",
            "module m.{ }",
            "open { }",
            "module m n { }",
        ):
            with self.subTest(text=text):
                with self.assertRaises(RefusalError) as caught:
                    unit(text)
                self.assertNotEqual(caught.exception.kind, "module")


class Modifiers(unittest.TestCase):
    def test_every_word(self):
        words = (
            "public protected private static final abstract native synchronize"
            "d transient "
            "volatile strictfp"
        ).split()
        for word in words:
            with self.subTest(word=word):
                found = member(f"{word} int x;")
                self.assertEqual(found.modifiers.words, (1,))

    def test_default_on_an_interface_method(self):
        found = member("default void f() { }", "interface")
        self.assertEqual(found.modifiers.words, (1,))

    def test_annotations_and_words_in_order(self):
        found = member("public @A static @B(1) final int x;")
        self.assertEqual(found.modifiers.words, (1, 4, 10))
        self.assertEqual(len(found.modifiers.annotations), 2)
        self.assertEqual(found.modifiers.order, (1, 2, 4, 5, 10))
        self.assertEqual(
            (found.modifiers.first, found.modifiers.last), (1, 10)
        )

    def test_a_word_twice(self):
        for text in (
            "public public int x;",
            "static final static int x;",
            "sealed sealed class A { }",
            "non-sealed non-sealed class A { }",
        ):
            with self.subTest(text=text):
                refused_member(self, text)

    def test_sealed_and_permits(self):
        found = only("public sealed class A permits B, C.D { }")
        self.assertEqual(found.modifiers.words, (0, 1))
        self.assertEqual(len(found.permits), 2)
        found = only("sealed interface A extends X permits B { }")
        self.assertEqual((len(found.extends), len(found.permits)), (1, 1))
        found = only("abstract sealed class A { }")
        self.assertEqual(found.modifiers.words, (0, 1))

    def test_sealed_before_an_annotation(self):
        found = only("sealed @A class B { }")
        self.assertEqual(len(found.modifiers.annotations), 1)

    def test_non_sealed(self):
        found = only("public non-sealed class A extends B { }")
        self.assertEqual(found.modifiers.words, (0, 1))
        self.assertEqual(found.modifiers.order, (0, 1))
        self.assertEqual((found.modifiers.first, found.modifiers.last), (0, 3))
        self.assertEqual(found.name, 5)
        found = only("non-sealed interface A extends B { }")
        self.assertEqual(found.modifiers.last, 2)

    def test_non_sealed_with_space_or_comment(self):
        for text in (
            "non -sealed class A { }",
            "non- sealed class A { }",
            "non/**/-sealed class A { }",
            "non-/**/sealed class A { }",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_sealed_and_non_as_names(self):
        found = member("sealed x;")
        self.assertIsInstance(found, tree.FieldDecl)
        self.assertIsNone(found.modifiers)
        found = member("non x;")
        self.assertIsNone(found.modifiers)
        found = member("int sealed, non, permits;")
        self.assertEqual(len(found.declarators), 3)

    def test_permits_as_a_name(self):
        found = only("class A { int permits; void permits() { } }")
        self.assertEqual(names(found.members), ["FieldDecl", "MethodDecl"])


class Classes(unittest.TestCase):
    def test_the_smallest(self):
        found = only("class A { }")
        self.assertIsInstance(found, tree.ClassDecl)
        self.assertEqual((found.first, found.last, found.name), (0, 3, 1))
        self.assertEqual(
            (found.modifiers, found.type_parameters, found.members),
            (None, (), ()),
        )
        self.assertEqual(
            (found.extends, found.implements, found.permits), (None, (), ())
        )

    def test_the_span_starts_at_the_modifiers(self):
        found = only("@A public final class B { }")
        self.assertEqual((found.first, found.last, found.name), (0, 7, 5))

    def test_a_full_header(self):
        found = only(
            "class A<T extends B & C, U> extends D<T> implements "
            "E, F.G permits H { int x; }"
        )
        self.assertEqual(len(found.type_parameters), 2)
        self.assertIsInstance(found.extends, tree.ClassType)
        self.assertEqual(len(found.implements), 2)
        self.assertEqual(len(found.permits), 1)
        self.assertEqual(names(found.members), ["FieldDecl"])

    def test_header_order_and_shape(self):
        for text in (
            "class A implements B extends C { }",
            "class A extends B, C { }",
            "class A permits B implements C { }",
            "class A extends { }",
            "class A implements { }",
            "class A permits { }",
            "class A<> { }",
            "class A<T { }",
            "class { }",
            "class 1 { }",
            "class A { ",
            "class A }",
            "class A extends int { }",
            "class A extends B[] { }",
            "class A implements B<> { }",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_names_that_a_type_may_not_have(self):
        for word in ("var", "yield", "record", "sealed", "permits"):
            for kind in ("class", "interface", "enum", "@interface"):
                with self.subTest(word=word, kind=kind):
                    refused(self, f"{kind} {word} {{ }}")
            with self.subTest(word=word, kind="record"):
                refused(self, f"record {word}() {{ }}")

    def test_contextual_words_as_names_of_members(self):
        found = only("class A { int var; int yield; int record; int sealed; }")
        self.assertEqual(len(found.members), 4)

    def test_a_member_type_in_each_form(self):
        found = only(
            "class A { class B { } interface C { } enum D { } "
            "record E() { } @interface F { } static class G { } }"
        )
        self.assertEqual(
            names(found.members),
            [
                "ClassDecl",
                "InterfaceDecl",
                "EnumDecl",
                "RecordDecl",
                "AnnotationTypeDecl",
                "ClassDecl",
            ],
        )
        self.assertEqual(found.members[5].modifiers.words, (26,))

    def test_lone_semicolons_in_a_body(self):
        found = only("class A { ; int x; ; ; }")
        self.assertEqual(names(found.members), ["FieldDecl"])


class Interfaces(unittest.TestCase):
    def test_a_header(self):
        found = only(
            "interface A<T> extends B, C<T> permits D { int X = 1; void f(); }"
        )
        self.assertIsInstance(found, tree.InterfaceDecl)
        self.assertEqual((len(found.extends), len(found.permits)), (2, 1))
        self.assertEqual(names(found.members), ["FieldDecl", "MethodDecl"])

    def test_methods_in_each_form(self):
        found = only(
            "interface A { default void a() { } static void b() { "
            "} private void c() { } void d(); }"
        )
        self.assertEqual(
            [member.body is None for member in found.members],
            [False, False, False, True],
        )

    def test_what_an_interface_has_no_place_for(self):
        for text in (
            "interface A { A() { } }",
            "interface A { { } }",
            "interface A { static { } }",
            "interface A implements B { }",
            "interface A extends { }",
        ):
            with self.subTest(text=text):
                refused(self, text)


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
                refused(self, text)


class Records(unittest.TestCase):
    def test_components(self):
        found = only(
            "record A(int x, @B String y, List<C> z, int... w) "
            "implements D, E { }"
        )
        self.assertIsInstance(found, tree.RecordDecl)
        self.assertEqual(len(found.components), 4)
        first, second, third, last = found.components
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
        self.assertIsInstance(first, tree.CompactConstructorDecl)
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
                refused(self, text)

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
        self.assertIsInstance(found, tree.AnnotationTypeDecl)
        plain, literal, array, annotation, field, nested, dimensioned = (
            found.members
        )
        self.assertIsNone(plain.default_value)
        self.assertIsInstance(literal.default_value, tree.Literal)
        self.assertIsInstance(array.default_value, tree.ElementArray)
        self.assertIsInstance(annotation.default_value, tree.Annotation)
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
                refused(self, text)


class Fields(unittest.TestCase):
    def test_one_and_many(self):
        found = member("int a, b[] = {1}, c = 2;")
        self.assertIsInstance(found, tree.FieldDecl)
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
                self.assertIsInstance(member(text), tree.FieldDecl)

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
                refused_member(self, text)


class Methods(unittest.TestCase):
    def test_the_smallest(self):
        found = member("void f() { }")
        self.assertIsInstance(found, tree.MethodDecl)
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
        refused_member(self, "void f(int x, A this) { }")
        refused_member(self, "void f(A... this) { }")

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
                refused_member(self, text)

    def test_generic_methods(self):
        found = member("<T, U extends Comparable<U>> T f() { return null; }")
        self.assertEqual(len(found.type_parameters), 2)
        self.assertEqual(found.first, 1)

    def test_statements_in_the_body_are_the_statement_grammar(self):
        found = member("void f() { int x = 1; if (x > 0) { x++; } else x--; }")
        self.assertEqual(len(found.body.statements), 2)


class Constructors(unittest.TestCase):
    def test_the_smallest(self):
        found = member("A() { }")
        self.assertIsInstance(found, tree.ConstructorDecl)
        self.assertEqual((found.first, found.last, found.name), (1, 5, 1))
        self.assertEqual(
            (
                found.modifiers,
                found.type_parameters,
                found.parameters,
                found.throws,
            ),
            (None, (), (), ()),
        )

    def test_modifiers_parameters_and_throws(self):
        found = member("@B private A(int x, String... y) throws C, D { }")
        self.assertEqual(len(found.parameters), 2)
        self.assertEqual(len(found.throws), 2)
        self.assertEqual(found.first, 1)
        self.assertEqual(len(found.modifiers.annotations), 1)

    def test_generic(self):
        found = member("public <T> A(T t) { }")
        self.assertEqual(len(found.type_parameters), 1)

    def test_an_enum_and_a_record_have_them(self):
        self.assertIsInstance(member("A() { }", "enum"), tree.ConstructorDecl)
        self.assertIsInstance(
            member("A(int x) { }", "record"), tree.ConstructorDecl
        )

    def test_the_name_is_the_name_of_the_type(self):
        refused(self, "class A { B() { } }")
        refused(self, "class A { B(); }")
        refused(self, "class A { void f() { } g() { } }")
        refused(self, "class A { a() { } }")

    def test_no_constructor_where_the_kind_has_none(self):
        for kind in ("interface", "annotation"):
            refused_member(self, "A() { }", kind)

    def test_an_anonymous_body_has_none(self):
        parser = grammar("new A() { B() { } }")
        with self.assertRaises(RefusalError):
            parser.parse_expression()

    def test_explicit_calls(self):
        found = member("A() { this(1); }")
        call = found.body.statements[0].expression
        self.assertIsInstance(call, tree.ConstructorCall)
        found = member("A() { super(); f(); }")
        self.assertEqual(len(found.body.statements), 2)
        self.assertIsInstance(
            member("A() { a.super(1); }").body.statements[0].expression,
            tree.ConstructorCall,
        )
        self.assertIsInstance(
            member("A() { new B().super(1); }").body.statements[0].expression,
            tree.ConstructorCall,
        )

    def test_an_explicit_call_only_comes_first(self):
        for text in (
            "void f() { this(); }",
            "void f() { super(); }",
            "{ this(); }",
            "static { super(); }",
        ):
            with self.subTest(text=text):
                refused_member(self, text)

    def test_a_statement_before_the_call_is_newer_than_java_21(self):
        for text in ("A() { f(); this(1); }", "A() { this(); super(); }"):
            with self.subTest(text=text):
                parser = grammar(f"A {text}")
                parser.advance()
                with self.assertRaises(RefusalError) as caught:
                    parser.parse_member(0, "class")
                self.assertEqual(caught.exception.kind, "newer")
                self.assertEqual(caught.exception.at, 5)

    def test_a_call_with_type_arguments(self):
        for text, qualifier in (
            ("A() { <T>this(1); }", None),
            ("A() { <T, U>super(); }", None),
            ("A() { a.<T>super(1); }", "NameExpression"),
            ("A() { new B().<T>super(1); }", "ClassCreation"),
        ):
            with self.subTest(text=text):
                call = member(text).body.statements[0].expression
                self.assertIsInstance(call, tree.ConstructorCall)
                self.assertEqual(
                    len(call.type_arguments), 2 if "U" in text else 1
                )
                kind = (
                    None
                    if call.qualifier is None
                    else type(call.qualifier).__name__
                )
                self.assertEqual(kind, qualifier)

    def test_a_call_without_type_arguments_has_none(self):
        self.assertIsNone(
            member("A() { this(1); }")
            .body.statements[0]
            .expression.type_arguments
        )

    def test_type_arguments_need_a_call(self):
        for text in (
            "A() { <T>this; }",
            "A() { <T>f(); }",
            "A() { <T>super.f(); }",
            "A() { a.<T>super; }",
            "A() { <T>; }",
        ):
            with self.subTest(text=text):
                refused_member(self, text)

    def test_a_compact_constructor_is_a_record_only(self):
        for kind in ("class", "enum", "interface", "anonymous"):
            refused_member(self, "A { }", kind)

    def test_a_compact_constructor_has_no_call(self):
        refused(self, "record A() { A { this(); } }")


class Initialisers(unittest.TestCase):
    def test_instance_and_static(self):
        found = member("{ int x = 1; }")
        self.assertIsInstance(found, tree.Initializer)
        self.assertEqual(
            (found.first, found.last, found.is_static), (1, 7, False)
        )
        found = member("static { }")
        self.assertEqual(
            (found.first, found.last, found.is_static), (1, 3, True)
        )
        self.assertEqual((found.body.first, found.body.last), (2, 3))

    def test_where_they_stand(self):
        self.assertIsInstance(member("{ }", "anonymous"), tree.Initializer)
        self.assertIsInstance(member("{ }", "enum"), tree.Initializer)
        self.assertTrue(member("static { }", "record").is_static)
        refused_member(self, "{ }", "record")
        for kind in ("interface", "annotation"):
            refused_member(self, "{ }", kind)
            refused_member(self, "static { }", kind)

    def test_a_static_member_that_is_not_one(self):
        self.assertIsInstance(member("static int x;"), tree.FieldDecl)
        self.assertIsInstance(member("static class B { }"), tree.ClassDecl)


class AnonymousBodies(unittest.TestCase):
    def test_in_an_expression(self):
        parser = grammar("new A() { int x; void f() { } { } }")
        found = parser.parse_expression()
        self.assertEqual(
            names(found.body), ["FieldDecl", "MethodDecl", "Initializer"]
        )
        self.assertEqual(parser.pos, len(parser.tokens))

    def test_the_hook_reads_braces_and_members(self):
        parser = grammar("{ int x; ; void f(); }")
        found = parser.parse_class_body()
        self.assertEqual(names(found), ["FieldDecl", "MethodDecl"])
        self.assertEqual(parser.pos, len(parser.tokens))

    def test_a_body_must_be_closed(self):
        for text in ("{ int x;", "{", "}", "{ int }"):
            with self.subTest(text=text):
                with self.assertRaises(RefusalError):
                    grammar(text).parse_class_body()

    def test_a_local_type_reaches_the_hook(self):
        parser = grammar("class B { int x; }")
        found = parser.parse_block_statement()
        self.assertIsInstance(found, tree.LocalClassStatement)
        self.assertEqual(names(found.declaration.members), ["FieldDecl"])
        parser = grammar("record B(int x) { }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration, tree.RecordDecl
        )
        parser = grammar("final class B { }")
        self.assertEqual(
            parser.parse_block_statement().declaration.modifiers.words, (0,)
        )
        parser = grammar("enum B { C }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration, tree.EnumDecl
        )
        parser = grammar("interface B { }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration, tree.InterfaceDecl
        )

    def test_the_hook_refuses_what_is_not_a_declaration(self):
        for text in ("int x;", "x", "@A", ";", "record x;", "record"):
            with self.subTest(text=text):
                with self.assertRaises(RefusalError):
                    grammar(text).parse_type_declaration(None)


class Annotations(unittest.TestCase):
    def test_on_every_kind_of_declaration(self):
        found = unit(
            "@A class B { @C int x; @D(1) void f(@E int p) { } @F "
            "B() { } @G class H { } @H enum I { @J K } }"
        )
        self.assertEqual(len(found.types), 1)
        self.assertEqual(len(found.types[0].members), 5)

    def test_elements(self):
        found = only(
            "@A(1) @B(x = 2, y = {3, 4}, z = @C) @D() @E(f.G) class H { }"
        )
        first, second, third, fourth = found.modifiers.annotations
        self.assertEqual(len(first.arguments), 1)
        self.assertEqual(len(second.arguments), 3)
        self.assertEqual((third.arguments, third.has_brackets), ((), True))
        self.assertIsInstance(fourth.arguments[0].value, tree.MemberChain)

    def test_what_is_refused(self):
        for text in (
            "@A(1 class B { }",
            "@A( class B { }",
            "@A(x =) class B { }",
            "@ class B { }",
            "@A(,) class B { }",
            "@A(x = 1 y = 2) class B { }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Nesting(unittest.TestCase):
    def test_a_class_body_adds_a_level(self):
        for depth in (1, 2, 5):
            text = "class A { " * depth + "}" * depth
            with self.subTest(depth=depth):
                self.assertEqual(len(unit(text).types), 1)

    def test_the_limit_for_member_classes(self):
        text = "class A { " * 64 + "}" * 64
        self.assertEqual(len(unit(text).types), 1)
        refused(self, "class A { " * 65 + "}" * 65, "nesting")

    def test_the_limit_for_enums(self):
        text = "enum A { ; " + "class B { " * 63 + "}" * 63 + " }"
        self.assertEqual(len(unit(text).types), 1)
        refused(
            self,
            "enum A { ; " + "class B { " * 64 + "}" * 64 + " }",
            "nesting",
        )

    def test_a_constant_body_is_a_level_and_so_are_its_arguments(self):
        refused(self, "enum A { B { " * 65 + "}" * 65 + " }", "nesting")

    def test_a_method_body_adds_a_level(self):
        text = (
            "class A { void f() { "
            + "class B { void f() { " * 31
            + "}  }" * 31
            + " } }"
        )
        self.assertEqual(len(unit(text).types), 1)
        text = (
            "class A { void f() { "
            + "class B { void f() { " * 32
            + "}  }" * 32
            + " } }"
        )
        refused(self, text, "nesting")

    def test_an_anonymous_body_counts_as_three_levels(self):
        # Java decision 008 (Q99): the class body, its block and the
        # member in it. In a method: 2 levels of the outer class and
        # method, then 4 for each anonymous class.
        def method(depth):
            return (
                "class X { void f() { "
                + "new A() { void f() { " * depth
                + "}  }; " * depth
                + " } }"
            )

        def field(depth):
            return (
                "class X { Object o = "
                + "new A() { Object o = " * depth
                + "null;"
                + "}; " * depth
                + "}"
            )

        self.assertEqual(len(unit(method(15)).types), 1)
        refused(self, method(16), "nesting")
        self.assertEqual(len(unit(field(21)).types), 1)
        refused(self, field(22), "nesting")


class Random(unittest.TestCase):
    PIECES = (
        "class",
        "A",
        "{",
        "}",
        "(",
        ")",
        ";",
        "int",
        "x",
        "=",
        "1",
        "enum",
        "record",
        "interface",
        "@",
        "sealed",
        "non",
        "-",
        "permits",
        "extends",
        "implements",
        "public",
        "static",
        ",",
        "<",
        ">",
        "void",
        "this",
        "super",
        "default",
        "...",
        "[",
        "]",
        "import",
        "package",
        ".",
        "*",
        "throws",
        "new",
    )

    def test_only_a_tree_or_a_refusal(self):
        generator = random.Random(9)
        for _ in range(600):
            text = " ".join(
                generator.choice(self.PIECES)
                for _ in range(generator.randint(1, 14))
            )
            lexed = lex(text)
            self.assertIsNone(lexed.error)
            try:
                found = grammar(text).parse_compilation_unit()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"))
            else:
                self.assertIsInstance(found, tree.CompilationUnit)

    def test_a_cut_of_a_valid_file_is_refused_or_read(self):
        source = (
            "package p; import a.B; @A public sealed class C<T> extends D perm"
            "its E { "
            "private int x = 1; C(int y) { this.x = y; } void f(int... a) thro"
            "ws G { } "
            "enum H { I, J(1) { }; } record K(int a) { K { } } @interface L { "
            "int m() default 1; } }"
        )
        for size in range(len(source)):
            text = source[:size]
            lexed = lex(text)
            if lexed.error is not None:
                continue
            try:
                grammar(text).parse_compilation_unit()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"))
        self.assertEqual(len(unit(source).types), 1)
