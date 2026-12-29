# python-kind: test
"""The grammar of expressions: names, calls, brackets and operators."""

import unittest

from javacheck.syntax import tree
from tests.expressions import Grammar, grammar, read, refused, shape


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
        self.assertIsInstance(found, tree.PrefixExpression)
        self.assertEqual((found.operator, found.first, found.last), (0, 0, 1))

    def test_nothing_is_not_an_expression(self):
        for text in ("", ")", ";", "class", "_", "int", "+"):
            with self.subTest(text=text):
                refused(self, text)


class Names(unittest.TestCase):
    def test_a_name(self):
        found = read("a")
        self.assertIsInstance(found, tree.NameExpression)
        self.assertEqual(found.name, 0)

    def test_contextual_words_are_names(self):
        for word in ("var", "record", "yield", "sealed", "when", "permits"):
            self.assertIsInstance(read(word), tree.NameExpression)

    def test_this_and_super(self):
        self.assertIsInstance(read("this"), tree.ThisExpression)
        found = read("super.x")
        self.assertIsInstance(found.root, tree.SuperExpression)
        found = read("this.x.y")
        self.assertEqual(shape(found), "this.F2.F4")
        self.assertEqual((found.first, found.last), (0, 4))

    def test_a_bare_super_refuses(self):
        refused(self, "super")
        refused(self, "super + 1")

    def test_qualified_this_and_super(self):
        found = read("Outer.this.x")
        self.assertEqual(shape(found), "N0.this.F4")
        self.assertEqual(shape(read("Outer.super.m()")), "N0.super.C4(0)")
        self.assertEqual(shape(read("a.b.C.this")), "N0.F2.F4.this")

    def test_this_after_a_call_refuses(self):
        refused(self, "f().this")
        refused(self, "f().class")
        refused(self, "a.b().class")
        refused(self, "a.@")

    def test_a_dot_and_a_keyword_that_is_not_a_link_refuses(self):
        refused(self, "a.if")
        refused(self, "a.")

    def test_explicit_constructor_calls(self):
        found = read("this(1, 2)")
        self.assertIsInstance(found, tree.ConstructorCall)
        self.assertEqual(
            (found.keyword, found.qualifier, len(found.arguments)),
            (0, None, 2),
        )
        found = read("super()")
        self.assertEqual((found.keyword, found.first, found.last), (0, 0, 2))
        found = read("outer.super(x)")
        self.assertEqual((found.keyword, found.first, found.last), (2, 0, 5))
        self.assertIsInstance(found.qualifier, tree.NameExpression)
        found = read("f().g.super(x)")
        self.assertIsInstance(found.qualifier, tree.MemberChain)

    def test_a_constructor_call_ends_the_chain(self):
        refused(self, "a.super(x).y")


class Calls(unittest.TestCase):
    def test_an_unqualified_call(self):
        found = read("f(a, b)")
        self.assertIsInstance(found, tree.UnqualifiedCall)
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
        refused(self, "<T>m()")
        refused(self, "a.<T>m")
        refused(self, "a.<T>")

    def test_a_call_on_a_call(self):
        found = read("f(1).g(2).h()")
        self.assertEqual(
            [type(link) for link in found.links], [tree.CallLink] * 2
        )
        self.assertIsInstance(found.root, tree.UnqualifiedCall)

    def test_arguments_are_expressions(self):
        found = read("f(a = 1, b ? c : d, x -> y, (int) z)")
        self.assertEqual(
            [type(argument) for argument in found.arguments],
            [tree.Assignment, tree.Conditional, tree.Lambda, tree.Cast],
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
                refused(self, text)

    def test_parse_arguments_alone(self):
        parser = grammar("(a, 1)")
        found = parser.parse_arguments()
        self.assertEqual((len(found), parser.pos), (2, 5))

    def test_an_index(self):
        found = read("a[0][b + 1]")
        self.assertEqual(len(found.links), 2)
        refused(self, "a[]")
        refused(self, "a[0")
        refused(self, "a[0,1]")

    def test_a_dot_new(self):
        found = read("outer.new Inner(1)")
        link = found.links[0]
        self.assertIsInstance(link, tree.NewLink)
        self.assertEqual((link.first, link.last), (1, 6))
        self.assertIsInstance(link.creation, tree.ClassCreation)
        self.assertEqual(link.creation.first, 2)
        found = read("a.new B<>() {}.c")
        self.assertEqual(len(found.links), 2)
        refused(self, "a.new int[3]")
        refused(self, "a.new")

    def test_a_long_postfix_run(self):
        found = read("a++ ++")
        self.assertIsInstance(found, tree.PostfixExpression)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertIsInstance(found.operand, tree.PostfixExpression)
        found = read("a.b[1]--")
        self.assertIsInstance(found.operand, tree.MemberChain)


class Brackets(unittest.TestCase):
    def test_parenthesised(self):
        found = read("(a)")
        self.assertIsInstance(found, tree.Parenthesized)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertEqual(
            shape(read("((a))")), "(Parenthesized (Parenthesized N2))"
        )
        refused(self, "()")
        refused(self, "(a")
        refused(self, "(a b)")

    def test_a_parenthesised_name_is_followed_by_links(self):
        found = read("(a).b(c)[0]")
        self.assertEqual(len(found.links), 2)
        self.assertIsInstance(found.root, tree.Parenthesized)

    def test_a_cast_to_a_name(self):
        found = read("(Foo) x")
        self.assertIsInstance(found, tree.Cast)
        self.assertEqual(
            (found.first, found.last, len(found.types)), (0, 3, 1)
        )
        self.assertIsInstance(found.types[0], tree.ClassType)

    def test_a_cast_against_a_parenthesised_name(self):
        self.assertIsInstance(read("(a) + b"), tree.AdditiveChain)
        self.assertIsInstance(read("(a) - b"), tree.AdditiveChain)
        self.assertIsInstance(read("(a) ++"), tree.PostfixExpression)
        self.assertIsInstance(read("(a) < b"), tree.RelationalChain)
        self.assertIsInstance(read("(a) ? b : c"), tree.Conditional)
        self.assertIsInstance(read("(Foo) !x"), tree.Cast)
        self.assertIsInstance(read("(Foo) ~x"), tree.Cast)
        self.assertIsInstance(read("(Foo) (x)"), tree.Cast)
        self.assertIsInstance(read("(Foo) 1"), tree.Cast)
        self.assertIsInstance(read('(Foo) "s"'), tree.Cast)
        self.assertIsInstance(read("(Foo) this"), tree.Cast)
        self.assertIsInstance(read("(Foo) new A()"), tree.Cast)
        self.assertIsInstance(read("(Foo) int.class"), tree.Cast)
        self.assertIsInstance(read("(Foo) switch (a) {}"), tree.Cast)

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
                self.assertIsInstance(found, tree.Cast)
                self.assertIsInstance(found.types[0], tree.PrimitiveType)

    def test_a_cast_to_an_array_type_is_a_reference_cast(self):
        self.assertIsInstance(read("(int[]) x"), tree.Cast)
        refused(self, "(int[]) - x")

    def test_a_generic_cast(self):
        found = read("(List<String>) x")
        self.assertIsInstance(found, tree.Cast)
        self.assertIsInstance(read("(a < b) ? c : d"), tree.Conditional)

    def test_an_intersection_cast(self):
        found = read("(A & B & C) x")
        self.assertEqual(len(found.types), 3)
        self.assertIsInstance(read("(a & b) + c"), tree.AdditiveChain)
        self.assertIsInstance(read("(a & b)"), tree.Parenthesized)
        refused(self, "(int & A) x")
        refused(self, "(A & int) x")

    def test_an_annotated_cast(self):
        self.assertIsInstance(read("(@A Foo) x"), tree.Cast)

    def test_casts_nest_without_recursion(self):
        found = read("(A) (B) (int) - x")
        self.assertEqual(
            shape(found), "(Cast (Cast (Cast (PrefixExpression N10))))"
        )
        self.assertEqual((found.first, found.last), (0, 10))

    def test_a_cast_of_a_lambda(self):
        found = read("(Runnable) () -> x")
        self.assertIsInstance(found, tree.Cast)
        self.assertIsInstance(found.operand, tree.Lambda)
        found = read("(Function) y -> x")
        self.assertIsInstance(found.operand, tree.Lambda)
        found = read("(A) (B) (c) -> d")
        self.assertIsInstance(found.operand, tree.Cast)
        self.assertIsInstance(found.operand.operand, tree.Lambda)

    def test_a_lambda_is_not_an_operand_of_an_operator(self):
        refused(self, "a + x -> y")
        refused(self, "-x -> y")
        refused(self, "a + (x) -> y")

    def test_lambdas_where_an_expression_starts(self):
        for text in ("x -> y", "(x, y) -> z", "() -> 1", "a = x -> y"):
            with self.subTest(text=text):
                read(text)
        found = read("a ? x -> 1 : y -> 2")
        self.assertIsInstance(found.when_true, tree.Lambda)
        self.assertIsInstance(found.when_false, tree.Lambda)

    def test_a_bracket_not_closed_looks_for_a_lambda_and_refuses(self):
        refused(self, "((a)")
        refused(self, "(a, b")


class Operators(unittest.TestCase):
    def test_prefix(self):
        for operator in ("+", "-", "++", "--", "!", "~"):
            with self.subTest(operator=operator):
                found = read(f"{operator}a")
                self.assertIsInstance(found, tree.PrefixExpression)
                self.assertEqual((found.operator, found.last), (0, 1))

    def test_prefix_operators_nest_without_recursion(self):
        found = read("- ! ~ + a")
        self.assertEqual(
            shape(found),
            "(PrefixExpression (PrefixExpression "
            "(PrefixExpression (PrefixExpression N4))))",
        )

    def test_precedence(self):
        self.assertEqual(
            shape(read("a + b * c")), "(Additive N0 (Multiplicative N2 N4))"
        )
        self.assertEqual(
            shape(read("a * b + c")), "(Additive (Multiplicative N0 N2) N4)"
        )
        self.assertEqual(
            shape(read("a + b * c - d")),
            "(Additive N0 (Multiplicative N2 N4) N6)",
        )
        self.assertEqual(
            shape(read("a || b && c | d ^ e & f == g < h << i + j * k")),
            "(Or N0 (And N2 (BitOr N4 (BitXor N6 (BitAnd N8 (Equality N10 "
            "(Relational N12 (Shift N14 (Additive N16 (Multiplicative N18 N20"
            "))))))))))",
        )
        self.assertEqual(
            shape(read("k * j + i << h < g == f & e ^ d | c && b || a")),
            "(Or (And (BitOr (BitXor (BitAnd (Equality (Relational (Shift "
            "(Additive (Multiplicative N0 N2) N4) N6) N8) N10) N12) N14) N16)"
            " N18) N20)",
        )

    def test_a_run_of_one_level_is_one_chain(self):
        found = read("a + b - c + d")
        self.assertEqual(len(found.operands), 4)
        self.assertEqual(found.operators, (1, 3, 5))
        self.assertEqual((found.first, found.last), (0, 6))

    def test_every_operator(self):
        for operator, kind in (
            ("||", tree.OrChain),
            ("&&", tree.AndChain),
            ("|", tree.BitOrChain),
            ("^", tree.BitXorChain),
            ("&", tree.BitAndChain),
            ("==", tree.EqualityChain),
            ("!=", tree.EqualityChain),
            ("<", tree.RelationalChain),
            ("<=", tree.RelationalChain),
            (">", tree.RelationalChain),
            (">=", tree.RelationalChain),
            ("<<", tree.ShiftChain),
            (">>", tree.ShiftChain),
            (">>>", tree.ShiftChain),
            ("+", tree.AdditiveChain),
            ("-", tree.AdditiveChain),
            ("*", tree.MultiplicativeChain),
            ("/", tree.MultiplicativeChain),
            ("%", tree.MultiplicativeChain),
        ):
            with self.subTest(operator=operator):
                found = read(f"a {operator} b")
                self.assertIsInstance(found, kind)
                self.assertEqual(found.operators, (1,))
                found = read(f"a{operator}b")
                self.assertIsInstance(found, kind)

    def test_greater_than_signs(self):
        self.assertEqual(read("a >>> b").operators, (1,))
        self.assertEqual(read("a >= b").operators, (1,))
        self.assertIsInstance(read("a > b"), tree.RelationalChain)
        self.assertIsInstance(read("a >> b > c"), tree.RelationalChain)
        refused(self, "a >>>> b")
        refused(self, "a > = b")
        refused(self, "a >> = b")
        refused(self, "a > > b")
        refused(self, "a >")

    def test_a_missing_operand_refuses(self):
        for text in (
            "a +",
            "+ +",
            "a * * b",
            "a ||",
            "a ? b",
            "a ? b :",
            "a ?",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_instanceof(self):
        found = read("a instanceof B")
        self.assertIsInstance(found, tree.InstanceOf)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertIsInstance(found.test, tree.ClassType)
        found = read("a + b instanceof C[]")
        self.assertIsInstance(found.operand, tree.AdditiveChain)
        self.assertIsInstance(found.test, tree.ArrayType)
        found = read("a < b instanceof C")
        self.assertIsInstance(found, tree.InstanceOf)
        self.assertIsInstance(found.operand, tree.RelationalChain)
        found = read("a instanceof B == c")
        self.assertIsInstance(found, tree.EqualityChain)
        self.assertIsInstance(found.operands[0], tree.InstanceOf)
        found = read("a instanceof B && c instanceof D")
        self.assertIsInstance(found, tree.AndChain)
        found = read("a instanceof B<?>")
        self.assertIsInstance(found, tree.InstanceOf)
        found = read("a instanceof B ? c : d")
        self.assertIsInstance(found.condition, tree.InstanceOf)

    def test_instanceof_with_a_pattern(self):
        found = read("a instanceof B b")
        self.assertIsInstance(found.test, tree.TypePattern)
        found = read("a instanceof final B b")
        self.assertIsInstance(found.test, tree.TypePattern)
        found = read("a instanceof P()")
        self.assertIsInstance(found.test, tree.RecordPattern)

    def test_instanceof_refuses(self):
        refused(self, "a instanceof")
        refused(self, "a instanceof int")
        refused(self, "a instanceof 1")

    def test_conditional(self):
        found = read("a ? b : c")
        self.assertEqual((found.first, found.last), (0, 4))
        self.assertEqual(shape(found), "(Conditional N0 N2 N4)")
        found = read("a ? b : c ? d : e")
        self.assertIsInstance(found.when_false, tree.Conditional)
        found = read("a ? b ? c : d : e")
        self.assertIsInstance(found.when_true, tree.Conditional)
        found = read("a || b ? c + 1 : d * 2")
        self.assertIsInstance(found.condition, tree.OrChain)
        found = read("a ? b = 1 : c")
        self.assertIsInstance(found.when_true, tree.Assignment)

    def test_assignment(self):
        for operator in (
            "=",
            "+=",
            "-=",
            "*=",
            "/=",
            "%=",
            "&=",
            "|=",
            "^=",
            "<<=",
            ">>=",
            ">>>=",
        ):
            with self.subTest(operator=operator):
                found = read(f"a {operator} 1")
                self.assertIsInstance(found, tree.Assignment)
                self.assertEqual(found.operator, 1)
                self.assertEqual((found.first, found.last), (0, 2))
        found = read("a>>>=b")
        self.assertEqual((found.operator, found.last), (1, 2))

    def test_assignment_is_right_associative(self):
        found = read("a = b += c")
        self.assertEqual(shape(found), "(Assignment N0 (Assignment N2 N4))")
        self.assertEqual((found.first, found.last), (0, 4))
        found = read("a = b ? c : d")
        self.assertIsInstance(found.value, tree.Conditional)
        found = read("a = x -> y")
        self.assertIsInstance(found.value, tree.Lambda)

    def test_assignment_targets(self):
        for text in (
            "a = 1",
            "this.a = 1",
            "a.b = 1",
            "a[0] = 1",
            "f().b = 1",
            "(a) = 1",
            "a.b[1] = 1",
            "a[0].b = 1",
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.Assignment)
        for text in (
            "1 = 2",
            "f() = 1",
            "a.f() = 1",
            "a + b = 1",
            "a++ = 1",
            "a ? b : c = 1",
            "this = 1",
            "a.length() += 1",
            "(int) a = 1",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_conditional_alone_has_no_assignment(self):
        parser = grammar("a = 1")
        parser.parse_conditional()
        self.assertEqual(parser.pos, 1)

    def test_a_comparison_with_generics_look_alike(self):
        found = read("a < b > c")
        self.assertIsInstance(found, tree.RelationalChain)
        self.assertEqual(len(found.operands), 3)
        found = read("a < b && c > d")
        self.assertIsInstance(found, tree.AndChain)
        found = read("f(a < b, c > d)")
        self.assertEqual(len(found.arguments), 2)
