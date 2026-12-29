# python-kind: test
"""The grammar of a file, its types and their members."""

import unittest

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from tests.units import member, only, refused, refused_member, unit


def names(found):
    """List the kinds of node of a sequence of nodes.

    Args:
        found: The nodes.

    Returns:
        The class name of each node, in order.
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
