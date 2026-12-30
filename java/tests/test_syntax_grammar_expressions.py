# python-kind: test
"""The grammar of expressions: names, calls and brackets."""

import unittest

from javacheck.syntax import tree_exprs, tree_types
from tests.test_expressions import grammar, read, refused, shape


class Literals(unittest.TestCase):
    def test_every_kind(self):
        for text, kind in (
            ("1", "int"),
            ("1.5", "float"),
            ("'c'", "char"),
            ('"s"', "string"),
            ('"""\n x\n """', "textblock"),
            ("true", "true"),
            ("false", "false"),
            ("null", "null"),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertEqual(
                    (found.kind, found.first, found.last), (kind, 0, 0)
                )

    def test_a_signed_number_is_a_prefix(self):
        found = read("-1")
        self.assertIsInstance(found, tree_exprs.PrefixExpression)
        self.assertEqual((found.operator, found.first, found.last), (0, 0, 1))

    def test_nothing_is_not_an_expression(self):
        for text in ("", ")", ";", "class", "_", "int", "+"):
            with self.subTest(text=text):
                refused(text)


class Names(unittest.TestCase):
    def test_a_name(self):
        found = read("a")
        self.assertIsInstance(found, tree_exprs.NameExpression)
        self.assertEqual(found.name, 0)

    def test_contextual_words_are_names(self):
        for word in ("var", "record", "yield", "sealed", "when", "permits"):
            self.assertIsInstance(read(word), tree_exprs.NameExpression)

    def test_this_and_super(self):
        self.assertIsInstance(read("this"), tree_exprs.ThisExpression)
        found = read("super.x")
        self.assertIsInstance(found.root, tree_exprs.SuperExpression)
        found = read("this.x.y")
        self.assertEqual(shape(found), "this.F2.F4")
        self.assertEqual((found.first, found.last), (0, 4))

    def test_a_bare_super_refuses(self):
        refused("super")
        refused("super + 1")

    def test_qualified_this_and_super(self):
        found = read("Outer.this.x")
        self.assertEqual(shape(found), "N0.this.F4")
        self.assertEqual(shape(read("Outer.super.m()")), "N0.super.C4(0)")
        self.assertEqual(shape(read("a.b.C.this")), "N0.F2.F4.this")

    def test_this_after_a_call_refuses(self):
        refused("f().this")
        refused("f().class")
        refused("a.b().class")
        refused("a.@")

    def test_a_dot_and_a_keyword_that_is_not_a_link_refuses(self):
        refused("a.if")
        refused("a.")

    def test_explicit_constructor_calls(self):
        found = read("this(1, 2)")
        self.assertIsInstance(found, tree_exprs.ConstructorCall)
        self.assertEqual(
            (found.keyword, found.qualifier, len(found.arguments)),
            (0, None, 2),
        )
        found = read("super()")
        self.assertEqual((found.keyword, found.first, found.last), (0, 0, 2))
        found = read("outer.super(x)")
        self.assertEqual((found.keyword, found.first, found.last), (2, 0, 5))
        self.assertIsInstance(found.qualifier, tree_exprs.NameExpression)
        found = read("f().g.super(x)")
        self.assertIsInstance(found.qualifier, tree_exprs.MemberChain)

    def test_a_constructor_call_ends_the_chain(self):
        refused("a.super(x).y")


class Calls(unittest.TestCase):
    def test_an_unqualified_call(self):
        found = read("f(a, b)")
        self.assertIsInstance(found, tree_exprs.UnqualifiedCall)
        self.assertEqual(
            (found.name, len(found.arguments), found.last), (0, 2, 5)
        )
        self.assertEqual(read("f()").arguments, ())

    def test_a_member_chain(self):
        found = read("a.b(c)[d].e")
        self.assertEqual(shape(found), "N0.C2(1)[N7].F10")
        self.assertEqual((found.first, found.last), (0, 10))

    def test_link_spans(self):
        found = read("a.b(c)[d].e")
        spans = [(link.first, link.last) for link in found.links]
        self.assertEqual(spans, [(1, 5), (6, 8), (9, 10)])

    def test_explicit_type_arguments(self):
        found = read("a.<T, U>m(x)")
        link = found.links[0]
        self.assertEqual(len(link.type_arguments), 2)
        self.assertEqual(
            (link.first, link.last, link.arguments[0].first), (1, 10, 9)
        )
        found = read("super.<T>m()")
        self.assertEqual(len(found.links[0].type_arguments), 1)
        refused("<T>m()")
        refused("a.<T>m")
        refused("a.<T>")

    def test_a_call_on_a_call(self):
        found = read("f(1).g(2).h()")
        self.assertEqual(
            [type(link) for link in found.links], [tree_exprs.CallLink] * 2
        )
        self.assertIsInstance(found.root, tree_exprs.UnqualifiedCall)

    def test_arguments_are_expressions(self):
        found = read("f(a = 1, b ? c : d, x -> y, (int) z)")
        self.assertEqual(
            [type(argument) for argument in found.arguments],
            [
                tree_exprs.Assignment,
                tree_exprs.Conditional,
                tree_exprs.Lambda,
                tree_exprs.Cast,
            ],
        )

    def test_arguments_refuse(self):
        for text in (
            "f(",
            "f(,)",
            "f(a,)",
            "f(a b)",
            "f(a",
            "a.b(",
            "f(a,,b)",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_parse_arguments_alone(self):
        parser = grammar("(a, 1)")
        found = parser.parse_arguments()
        self.assertEqual((len(found), parser.pos), (2, 5))

    def test_an_index(self):
        found = read("a[0][b + 1]")
        self.assertEqual(len(found.links), 2)
        refused("a[]")
        refused("a[0")
        refused("a[0,1]")

    def test_a_dot_new(self):
        found = read("outer.new Inner(1)")
        link = found.links[0]
        self.assertIsInstance(link, tree_exprs.NewLink)
        self.assertEqual((link.first, link.last), (1, 6))
        self.assertIsInstance(link.creation, tree_exprs.ClassCreation)
        self.assertEqual(link.creation.first, 2)
        found = read("a.new B<>() {}.c")
        self.assertEqual(len(found.links), 2)
        refused("a.new int[3]")
        refused("a.new")

    def test_a_long_postfix_run(self):
        found = read("a++ ++")
        self.assertIsInstance(found, tree_exprs.PostfixExpression)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertIsInstance(found.operand, tree_exprs.PostfixExpression)
        found = read("a.b[1]--")
        self.assertIsInstance(found.operand, tree_exprs.MemberChain)


class Brackets(unittest.TestCase):
    def test_parenthesised(self):
        found = read("(a)")
        self.assertIsInstance(found, tree_exprs.Parenthesized)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertEqual(
            shape(read("((a))")), "(Parenthesized (Parenthesized N2))"
        )
        refused("()")
        refused("(a")
        refused("(a b)")

    def test_a_parenthesised_name_is_followed_by_links(self):
        found = read("(a).b(c)[0]")
        self.assertEqual(len(found.links), 2)
        self.assertIsInstance(found.root, tree_exprs.Parenthesized)

    def test_a_cast_to_a_name(self):
        found = read("(Foo) x")
        self.assertIsInstance(found, tree_exprs.Cast)
        self.assertEqual(
            (found.first, found.last, len(found.types)), (0, 3, 1)
        )
        self.assertIsInstance(found.types[0], tree_types.ClassType)

    def test_a_cast_against_a_parenthesised_name(self):
        self.assertIsInstance(read("(a) + b"), tree_exprs.AdditiveChain)
        self.assertIsInstance(read("(a) - b"), tree_exprs.AdditiveChain)
        self.assertIsInstance(read("(a) ++"), tree_exprs.PostfixExpression)
        self.assertIsInstance(read("(a) < b"), tree_exprs.RelationalChain)
        self.assertIsInstance(read("(a) ? b : c"), tree_exprs.Conditional)
        self.assertIsInstance(read("(Foo) !x"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) ~x"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) (x)"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) 1"), tree_exprs.Cast)
        self.assertIsInstance(read('(Foo) "s"'), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) this"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) new A()"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) int.class"), tree_exprs.Cast)
        self.assertIsInstance(read("(Foo) switch (a) {}"), tree_exprs.Cast)

    def test_a_cast_to_a_primitive_takes_a_sign(self):
        for text in (
            "(int) -x",
            "(int) +x",
            "(int) ++x",
            "(int) --x",
            "(long) ~x",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_exprs.Cast)
                self.assertIsInstance(found.types[0], tree_types.PrimitiveType)

    def test_a_cast_to_an_array_type_is_a_reference_cast(self):
        self.assertIsInstance(read("(int[]) x"), tree_exprs.Cast)
        refused("(int[]) - x")

    def test_a_generic_cast(self):
        found = read("(List<String>) x")
        self.assertIsInstance(found, tree_exprs.Cast)
        self.assertIsInstance(read("(a < b) ? c : d"), tree_exprs.Conditional)

    def test_an_intersection_cast(self):
        found = read("(A & B & C) x")
        self.assertEqual(len(found.types), 3)
        self.assertIsInstance(read("(a & b) + c"), tree_exprs.AdditiveChain)
        self.assertIsInstance(read("(a & b)"), tree_exprs.Parenthesized)
        refused("(int & A) x")
        refused("(A & int) x")

    def test_an_annotated_cast(self):
        self.assertIsInstance(read("(@A Foo) x"), tree_exprs.Cast)

    def test_casts_nest_without_recursion(self):
        found = read("(A) (B) (int) - x")
        self.assertEqual(
            shape(found), "(Cast (Cast (Cast (PrefixExpression N10))))"
        )
        self.assertEqual((found.first, found.last), (0, 10))

    def test_a_cast_of_a_lambda(self):
        found = read("(Runnable) () -> x")
        self.assertIsInstance(found, tree_exprs.Cast)
        self.assertIsInstance(found.operand, tree_exprs.Lambda)
        found = read("(Function) y -> x")
        self.assertIsInstance(found.operand, tree_exprs.Lambda)
        found = read("(A) (B) (c) -> d")
        self.assertIsInstance(found.operand, tree_exprs.Cast)
        self.assertIsInstance(found.operand.operand, tree_exprs.Lambda)

    def test_a_lambda_is_not_an_operand_of_an_operator(self):
        refused("a + x -> y")
        refused("-x -> y")
        refused("a + (x) -> y")

    def test_lambdas_where_an_expression_starts(self):
        for text in ("x -> y", "(x, y) -> z", "() -> 1", "a = x -> y"):
            with self.subTest(text=text):
                read(text)
        found = read("a ? x -> 1 : y -> 2")
        self.assertIsInstance(found.when_true, tree_exprs.Lambda)
        self.assertIsInstance(found.when_false, tree_exprs.Lambda)

    def test_a_bracket_not_closed_looks_for_a_lambda_and_refuses(self):
        refused("((a)")
        refused("(a, b")
