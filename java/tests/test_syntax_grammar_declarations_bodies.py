# python-kind: test
"""The grammar of constructors, bodies, annotations and nesting."""

import random
import unittest

from javacheck.syntax import tree_decls, tree_exprs, tree_stmts
from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.lexer import lex
from tests.test_syntax_grammar_declarations import names
from tests.test_units import (
    grammar,
    member,
    only,
    refused,
    refused_member,
    unit,
)


class Constructors(unittest.TestCase):
    def test_the_smallest(self):
        found = member("A() { }")
        self.assertIsInstance(found, tree_decls.ConstructorDecl)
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
        self.assertIsInstance(
            member("A() { }", "enum"), tree_decls.ConstructorDecl
        )
        self.assertIsInstance(
            member("A(int x) { }", "record"), tree_decls.ConstructorDecl
        )

    def test_the_name_is_the_name_of_the_type(self):
        refused("class A { B() { } }")
        refused("class A { B(); }")
        refused("class A { void f() { } g() { } }")
        refused("class A { a() { } }")

    def test_no_constructor_where_the_kind_has_none(self):
        for kind in ("interface", "annotation"):
            refused_member("A() { }", kind)

    def test_an_anonymous_body_has_none(self):
        parser = grammar("new A() { B() { } }")
        with self.assertRaises(RefusalError):
            parser.parse_expression()

    def test_explicit_calls(self):
        found = member("A() { this(1); }")
        call = found.body.statements[0].expression
        self.assertIsInstance(call, tree_exprs.ConstructorCall)
        found = member("A() { super(); f(); }")
        self.assertEqual(len(found.body.statements), 2)
        self.assertIsInstance(
            member("A() { a.super(1); }").body.statements[0].expression,
            tree_exprs.ConstructorCall,
        )
        self.assertIsInstance(
            member("A() { new B().super(1); }").body.statements[0].expression,
            tree_exprs.ConstructorCall,
        )

    def test_an_explicit_call_only_comes_first(self):
        for text in (
            "void f() { this(); }",
            "void f() { super(); }",
            "{ this(); }",
            "static { super(); }",
        ):
            with self.subTest(text=text):
                refused_member(text)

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
                self.assertIsInstance(call, tree_exprs.ConstructorCall)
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
                refused_member(text)

    def test_a_compact_constructor_is_a_record_only(self):
        for kind in ("class", "enum", "interface", "anonymous"):
            refused_member("A { }", kind)

    def test_a_compact_constructor_has_no_call(self):
        refused("record A() { A { this(); } }")


class Initialisers(unittest.TestCase):
    def test_instance_and_static(self):
        found = member("{ int x = 1; }")
        self.assertIsInstance(found, tree_decls.Initializer)
        self.assertEqual(
            (found.first, found.last, found.is_static), (1, 7, False)
        )
        found = member("static { }")
        self.assertEqual(
            (found.first, found.last, found.is_static), (1, 3, True)
        )
        self.assertEqual((found.body.first, found.body.last), (2, 3))

    def test_where_they_stand(self):
        self.assertIsInstance(
            member("{ }", "anonymous"), tree_decls.Initializer
        )
        self.assertIsInstance(member("{ }", "enum"), tree_decls.Initializer)
        self.assertTrue(member("static { }", "record").is_static)
        refused_member("{ }", "record")
        for kind in ("interface", "annotation"):
            refused_member("{ }", kind)
            refused_member("static { }", kind)

    def test_a_static_member_that_is_not_one(self):
        self.assertIsInstance(member("static int x;"), tree_decls.FieldDecl)
        self.assertIsInstance(
            member("static class B { }"), tree_decls.ClassDecl
        )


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
            with self.subTest(text=text), self.assertRaises(RefusalError):
                grammar(text).parse_class_body()

    def test_a_local_type_reaches_the_hook(self):
        parser = grammar("class B { int x; }")
        found = parser.parse_block_statement()
        self.assertIsInstance(found, tree_stmts.LocalClassStatement)
        self.assertEqual(names(found.declaration.members), ["FieldDecl"])
        parser = grammar("record B(int x) { }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration, tree_decls.RecordDecl
        )
        parser = grammar("final class B { }")
        self.assertEqual(
            parser.parse_block_statement().declaration.modifiers.words, (0,)
        )
        parser = grammar("enum B { C }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration, tree_decls.EnumDecl
        )
        parser = grammar("interface B { }")
        self.assertIsInstance(
            parser.parse_block_statement().declaration,
            tree_decls.InterfaceDecl,
        )

    def test_the_hook_refuses_what_is_not_a_declaration(self):
        for text in ("int x;", "x", "@A", ";", "record x;", "record"):
            with self.subTest(text=text), self.assertRaises(RefusalError):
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
        self.assertIsInstance(
            fourth.arguments[0].value, tree_exprs.MemberChain
        )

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
                refused(text)


def anonymous_method(depth):
    """A method that holds anonymous classes this many deep.

    Args:
        depth: The number of anonymous classes, one in the next.

    Returns:
        The Java text.
    """
    return (
        "class X { void f() { "
        + "new A() { void f() { " * depth
        + "}  }; " * depth
        + " } }"
    )


def anonymous_field(depth):
    """A field that holds anonymous classes this many deep.

    Args:
        depth: The number of anonymous classes, one in the next.

    Returns:
        The Java text.
    """
    return (
        "class X { Object o = "
        + "new A() { Object o = " * depth
        + "null;"
        + "}; " * depth
        + "}"
    )


class Nesting(unittest.TestCase):
    def test_a_class_body_adds_a_level(self):
        for depth in (1, 2, 5):
            text = "class A { " * depth + "}" * depth
            with self.subTest(depth=depth):
                self.assertEqual(len(unit(text).types), 1)

    def test_the_limit_for_member_classes(self):
        text = "class A { " * 64 + "}" * 64
        self.assertEqual(len(unit(text).types), 1)
        refused("class A { " * 65 + "}" * 65, "nesting")

    def test_the_limit_for_enums(self):
        text = "enum A { ; " + "class B { " * 63 + "}" * 63 + " }"
        self.assertEqual(len(unit(text).types), 1)
        refused("enum A { ; " + "class B { " * 64 + "}" * 64 + " }", "nesting")

    def test_a_constant_body_is_a_level_and_so_are_its_arguments(self):
        refused("enum A { B { " * 65 + "}" * 65 + " }", "nesting")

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
        refused(text, "nesting")

    def test_an_anonymous_body_counts_as_three_levels(self):
        # Java decision 008 (Q99): the class body, its block and the
        # member in it. In a method: 2 levels of the outer class and
        # method, then 4 for each anonymous class.
        self.assertEqual(len(unit(anonymous_method(15)).types), 1)
        refused(anonymous_method(16), "nesting")
        self.assertEqual(len(unit(anonymous_field(21)).types), 1)
        refused(anonymous_field(22), "nesting")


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
                self.assertIsInstance(found, tree_decls.CompilationUnit)

    def test_a_cut_of_a_valid_file_is_refused_or_read(self):
        source = (
            "package p; import a.B; @A public sealed class C<T> extends D perm"
            "its E { "
            "private int x = 1; C(int y) { this.x = y; } void f(int... a) thro"
            "ws G { } "
            "enum H { I, J(1) { }; } record K(int a) { K { } } @interface L { "
            "int m() default 1; } }"
        )
        for size, _ in enumerate(source):
            text = source[:size]
            lexed = lex(text)
            if lexed.error is not None:
                continue
            try:
                grammar(text).parse_compilation_unit()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"))
        self.assertEqual(len(unit(source).types), 1)
