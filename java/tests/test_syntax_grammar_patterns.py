# python-kind: test
"""The grammar of lambdas, method references and patterns."""

import unittest

from javacheck.syntax import tree_exprs, tree_stmts, tree_types
from tests.test_patterns import read, refused


def cases(text):
    """Read a switch and give its cases.

    Args:
        text: The Java text of a switch.

    Returns:
        The cases of the switch.
    """
    return read(text).cases


class Lambdas(unittest.TestCase):
    def test_one_name(self):
        found = read("x -> x")
        self.assertIsInstance(found, tree_exprs.Lambda)
        self.assertEqual(
            (found.first, found.last, found.has_brackets), (0, 2, False)
        )
        (one,) = found.parameters
        self.assertEqual(
            (one.name, one.type, one.modifiers, one.first, one.last),
            (0, None, None, 0, 0),
        )
        self.assertIsInstance(found.body, tree_exprs.NameExpression)

    def test_brackets_and_names(self):
        for text, count in (
            ("() -> 1", 0),
            ("(a) -> 1", 1),
            ("(a, b, c) -> 1", 3),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertTrue(found.has_brackets)
                self.assertEqual(len(found.parameters), count)
                self.assertTrue(
                    all(
                        parameter.type is None
                        for parameter in found.parameters
                    )
                )

    def test_typed_parameters(self):
        found = read("(int a, final String b, var c, List<X> d) -> a")
        kinds = [
            type(parameter.type).__name__ for parameter in found.parameters
        ]
        self.assertEqual(
            kinds, ["PrimitiveType", "ClassType", "ClassType", "ClassType"]
        )
        self.assertIsNone(found.parameters[0].modifiers)
        self.assertEqual(found.parameters[1].modifiers.words, (4,))
        self.assertEqual(
            (found.parameters[1].first, found.parameters[1].last), (4, 6)
        )

    def test_annotated_and_varargs_and_dimensions(self):
        found = read("(@A final int a[], String... b) -> a")
        first, second = found.parameters
        self.assertEqual(len(first.modifiers.annotations), 1)
        self.assertEqual(first.dimensions, 1)
        self.assertTrue(second.is_varargs)
        self.assertFalse(first.is_varargs)

    def test_a_block_body(self):
        found = read("x -> { x; }")
        self.assertIsInstance(found.body, tree_stmts.Block)
        self.assertEqual(found.last, 5)

    def test_the_body_is_an_expression_with_assignments(self):
        self.assertIsInstance(read("x -> y = 1").body, tree_exprs.Assignment)
        self.assertIsInstance(read("x -> y -> z").body, tree_exprs.Lambda)
        self.assertIsInstance(
            read("x -> a ? b : c").body, tree_exprs.Conditional
        )

    def test_a_lambda_where_an_expression_stands(self):
        found = read("run(x -> x, (a, b) -> a)")
        self.assertIsInstance(found.arguments[0], tree_exprs.Lambda)
        self.assertIsInstance(found.arguments[1], tree_exprs.Lambda)
        found = read("a = b -> c")
        self.assertIsInstance(found.value, tree_exprs.Lambda)
        found = read("p ? x -> 1 : y -> 2")
        self.assertIsInstance(found.when_true, tree_exprs.Lambda)
        self.assertIsInstance(found.when_false, tree_exprs.Lambda)

    def test_a_cast_lambda(self):
        found = read("(Runnable) () -> 1")
        self.assertIsInstance(found, tree_exprs.Cast)
        self.assertIsInstance(found.operand, tree_exprs.Lambda)
        found = read("(A & B) x -> x")
        self.assertEqual(len(found.types), 2)

    def test_against_a_bracketed_expression(self):
        for text, kind in (
            ("(a)", tree_exprs.Parenthesized),
            ("(a) + 1", tree_exprs.AdditiveChain),
            ("(a)(b)".replace("(b)", " + b"), tree_exprs.AdditiveChain),
            ("(a, b) -> 1", tree_exprs.Lambda),
            ("(a) -> 1", tree_exprs.Lambda),
            ("((a)) -> 1".replace("((a))", "(a)"), tree_exprs.Lambda),
            ("(a -> 1)", tree_exprs.Parenthesized),
            ("((a) -> 1)", tree_exprs.Parenthesized),
            ("(a + b) * c", tree_exprs.MultiplicativeChain),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), kind)

    def test_a_name_after_a_bracket_is_not_a_lambda(self):
        self.assertIsInstance(read("(a) -b"), tree_exprs.AdditiveChain)
        refused("(a, b)")

    def test_refused(self):
        for text in (
            "() ->",
            "-> 1",
            "x ->",
            "(a, ) -> 1",
            "(, a) -> 1",
            "(a -> 1",
            "(int a, b) -> 1",
            "(a, int b) -> 1",
            "(var a, b) -> 1",
            "(final a) -> 1",
            "(int... a, int b) -> 1",
            "(int) -> 1",
            "(_) -> 1",
            "_ -> 1",
            "this -> 1",
            "(this) -> 1",
            "(int a b) -> 1",
            "(a) -> { ",
            "x -> {",
            "(int a,) -> 1",
            "(String... ) -> 1",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_trailing_token_is_left(self):
        refused("x -> y z")


class MethodReferences(unittest.TestCase):
    def test_a_name_and_an_expression(self):
        found = read("System.out::println")
        self.assertIsInstance(found, tree_exprs.MethodReference)
        self.assertEqual((found.first, found.last, found.name), (0, 4, 4))
        self.assertIsInstance(found.target, tree_exprs.MemberChain)
        self.assertIsNone(found.type_arguments)
        found = read("this::run")
        self.assertIsInstance(found.target, tree_exprs.ThisExpression)
        found = read("super::run")
        self.assertIsInstance(found.target, tree_exprs.SuperExpression)
        found = read("f()::g")
        self.assertIsInstance(found.target, tree_exprs.UnqualifiedCall)
        found = read("(a)::g")
        self.assertIsInstance(found.target, tree_exprs.Parenthesized)

    def test_a_type_target(self):
        for text, kind in (
            ("List<String>::new", tree_types.ClassType),
            ("int[]::new", tree_types.ArrayType),
            ("String[]::clone", tree_types.ArrayType),
            ("Outer.Inner::new", tree_exprs.MemberChain),
            ("Map.Entry<K, V>::getKey", tree_types.ClassType),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_exprs.MethodReference)
                self.assertIsInstance(found.target, kind)

    def test_new_and_type_arguments(self):
        found = read("Foo::new")
        self.assertEqual((found.name, found.last), (2, 2))
        found = read("Foo::<String>bar")
        self.assertEqual(len(found.type_arguments), 1)
        self.assertEqual(found.name, 5)
        found = read("Foo::<A, B>new")
        self.assertEqual(len(found.type_arguments), 2)

    def test_as_an_argument_and_a_body(self):
        found = read("run(a::b, c::d)")
        self.assertTrue(
            all(
                isinstance(argument, tree_exprs.MethodReference)
                for argument in found.arguments
            )
        )
        self.assertIsInstance(
            read("x -> y::z").body, tree_exprs.MethodReference
        )
        self.assertIsInstance(
            read("p ? a::b : c::d").when_false, tree_exprs.MethodReference
        )

    def test_refused(self):
        for text in (
            "a::",
            "a::1",
            "a::<>b",
            "a::<int>b",
            "a::class",
            "a::b.c",
            "::a",
            "a::b::c",
            "a::<A>",
        ):
            with self.subTest(text=text):
                refused(text)


class Patterns(unittest.TestCase):
    def pattern(self, text):
        return read(text, "parse_pattern")

    def test_a_type_pattern(self):
        found = self.pattern("String s")
        self.assertIsInstance(found, tree_types.TypePattern)
        self.assertEqual(
            (found.first, found.last, found.name, found.modifiers),
            (0, 1, 1, None),
        )
        self.assertIsInstance(found.type, tree_types.ClassType)

    def test_modifiers_and_generic_and_array_types(self):
        found = self.pattern("final String s")
        self.assertEqual(found.modifiers.words, (0,))
        self.assertEqual((found.first, found.last), (0, 2))
        found = self.pattern("@A final List<? extends X> l")
        self.assertEqual(len(found.modifiers.annotations), 1)
        self.assertEqual(found.modifiers.order, (0, 2))
        found = self.pattern("int[] a")
        self.assertIsInstance(found.type, tree_types.ArrayType)

    def test_a_record_pattern(self):
        found = self.pattern("Point(int x, int y)")
        self.assertIsInstance(found, tree_types.RecordPattern)
        self.assertEqual((found.first, found.last), (0, 7))
        self.assertEqual(
            [type(pattern).__name__ for pattern in found.patterns],
            ["TypePattern"] * 2,
        )
        self.assertIsInstance(found.patterns[0].type, tree_types.PrimitiveType)

    def test_nested_record_patterns(self):
        found = self.pattern("Line(Point(var a, var b), Point p)")
        self.assertIsInstance(found.patterns[0], tree_types.RecordPattern)
        self.assertIsInstance(found.patterns[1], tree_types.TypePattern)
        self.assertEqual(self.pattern("Empty()").patterns, ())
        found = self.pattern("Box<String>(var s)")
        self.assertIsNotNone(found.type.segments[0].arguments)
        found = self.pattern("Pair(final A a, @B C c)")
        self.assertIsNotNone(found.patterns[0].modifiers)
        self.assertEqual(len(found.patterns[1].modifiers.annotations), 1)

    def test_refused(self):
        for text in (
            "int i",
            "String",
            "String s t",
            "Point(",
            "Point(int x",
            "Point(int x,)",
            "Point(,)",
            "final Point(int x)",
            "@A Point(int x)",
            "int(x)",
            "Point() p",
            "Point(x)",
            "a.b",
            "String _",
            "String this",
            "Point(1)",
        ):
            with self.subTest(text=text):
                refused(text, "parse_pattern")

    def test_after_instanceof(self):
        for text, pattern in (
            ("a instanceof String", False),
            ("a instanceof String s", True),
            ("a instanceof final String s", True),
            ("a instanceof @A String s", True),
            ("a instanceof Point(int x, int y)", True),
            ("a instanceof List<String> l", True),
            ("a instanceof String[]", False),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_exprs.InstanceOf)
                self.assertEqual(
                    isinstance(
                        found.test,
                        (tree_types.TypePattern, tree_types.RecordPattern),
                    ),
                    pattern,
                )

    def test_instanceof_in_a_condition(self):
        found = read("a instanceof String s && s.isEmpty()")
        self.assertIsInstance(found, tree_exprs.AndChain)
        self.assertIsInstance(found.operands[0].test, tree_types.TypePattern)
        refused("a instanceof int i")
        refused("a instanceof")
