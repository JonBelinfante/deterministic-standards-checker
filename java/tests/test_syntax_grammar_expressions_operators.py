# python-kind: test
"""The grammar of expressions: operators, instanceof and assignment."""

import unittest

from javacheck.syntax import tree
from tests.expressions import grammar, read, refused, shape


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


class Instanceof(unittest.TestCase):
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


class Assignments(unittest.TestCase):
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
