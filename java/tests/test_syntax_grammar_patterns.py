# python-kind: test
"""The grammar of lambdas, method references, switches and patterns."""

import random
import unittest

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from tests.patterns import grammar, read, refused


def cases(text):
    """Give the cases.

    Args:
        text: The text.

    Returns:
        The result.
    """
    return read(text).cases


class Lambdas(unittest.TestCase):
    def test_one_name(self):
        found = read("x -> x")
        self.assertIsInstance(found, tree.Lambda)
        self.assertEqual(
            (found.first, found.last, found.has_brackets), (0, 2, False)
        )
        (one,) = found.parameters
        self.assertEqual(
            (one.name, one.type, one.modifiers, one.first, one.last),
            (0, None, None, 0, 0),
        )
        self.assertIsInstance(found.body, tree.NameExpression)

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
        self.assertIsInstance(found.body, tree.Block)
        self.assertEqual(found.last, 5)

    def test_the_body_is_an_expression_with_assignments(self):
        self.assertIsInstance(read("x -> y = 1").body, tree.Assignment)
        self.assertIsInstance(read("x -> y -> z").body, tree.Lambda)
        self.assertIsInstance(read("x -> a ? b : c").body, tree.Conditional)

    def test_a_lambda_where_an_expression_stands(self):
        found = read("run(x -> x, (a, b) -> a)")
        self.assertIsInstance(found.arguments[0], tree.Lambda)
        self.assertIsInstance(found.arguments[1], tree.Lambda)
        found = read("a = b -> c")
        self.assertIsInstance(found.value, tree.Lambda)
        found = read("p ? x -> 1 : y -> 2")
        self.assertIsInstance(found.when_true, tree.Lambda)
        self.assertIsInstance(found.when_false, tree.Lambda)

    def test_a_cast_lambda(self):
        found = read("(Runnable) () -> 1")
        self.assertIsInstance(found, tree.Cast)
        self.assertIsInstance(found.operand, tree.Lambda)
        found = read("(A & B) x -> x")
        self.assertEqual(len(found.types), 2)

    def test_against_a_bracketed_expression(self):
        for text, kind in (
            ("(a)", tree.Parenthesized),
            ("(a) + 1", tree.AdditiveChain),
            ("(a)(b)".replace("(b)", " + b"), tree.AdditiveChain),
            ("(a, b) -> 1", tree.Lambda),
            ("(a) -> 1", tree.Lambda),
            ("((a)) -> 1".replace("((a))", "(a)"), tree.Lambda),
            ("(a -> 1)", tree.Parenthesized),
            ("((a) -> 1)", tree.Parenthesized),
            ("(a + b) * c", tree.MultiplicativeChain),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), kind)

    def test_a_name_after_a_bracket_is_not_a_lambda(self):
        self.assertIsInstance(read("(a) -b"), tree.AdditiveChain)
        refused(self, "(a, b)")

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
                refused(self, text)

    def test_a_trailing_token_is_left(self):
        refused(self, "x -> y z")


class MethodReferences(unittest.TestCase):
    def test_a_name_and_an_expression(self):
        found = read("System.out::println")
        self.assertIsInstance(found, tree.MethodReference)
        self.assertEqual((found.first, found.last, found.name), (0, 4, 4))
        self.assertIsInstance(found.target, tree.MemberChain)
        self.assertIsNone(found.type_arguments)
        found = read("this::run")
        self.assertIsInstance(found.target, tree.ThisExpression)
        found = read("super::run")
        self.assertIsInstance(found.target, tree.SuperExpression)
        found = read("f()::g")
        self.assertIsInstance(found.target, tree.UnqualifiedCall)
        found = read("(a)::g")
        self.assertIsInstance(found.target, tree.Parenthesized)

    def test_a_type_target(self):
        for text, kind in (
            ("List<String>::new", tree.ClassType),
            ("int[]::new", tree.ArrayType),
            ("String[]::clone", tree.ArrayType),
            ("Outer.Inner::new", tree.MemberChain),
            ("Map.Entry<K, V>::getKey", tree.ClassType),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree.MethodReference)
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
                isinstance(argument, tree.MethodReference)
                for argument in found.arguments
            )
        )
        self.assertIsInstance(read("x -> y::z").body, tree.MethodReference)
        self.assertIsInstance(
            read("p ? a::b : c::d").when_false, tree.MethodReference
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
                refused(self, text)


class Patterns(unittest.TestCase):
    def pattern(self, text):
        return read(text, "parse_pattern")

    def test_a_type_pattern(self):
        found = self.pattern("String s")
        self.assertIsInstance(found, tree.TypePattern)
        self.assertEqual(
            (found.first, found.last, found.name, found.modifiers),
            (0, 1, 1, None),
        )
        self.assertIsInstance(found.type, tree.ClassType)

    def test_modifiers_and_generic_and_array_types(self):
        found = self.pattern("final String s")
        self.assertEqual(found.modifiers.words, (0,))
        self.assertEqual((found.first, found.last), (0, 2))
        found = self.pattern("@A final List<? extends X> l")
        self.assertEqual(len(found.modifiers.annotations), 1)
        self.assertEqual(found.modifiers.order, (0, 2))
        found = self.pattern("int[] a")
        self.assertIsInstance(found.type, tree.ArrayType)

    def test_a_record_pattern(self):
        found = self.pattern("Point(int x, int y)")
        self.assertIsInstance(found, tree.RecordPattern)
        self.assertEqual((found.first, found.last), (0, 7))
        self.assertEqual(
            [type(pattern).__name__ for pattern in found.patterns],
            ["TypePattern"] * 2,
        )
        self.assertIsInstance(found.patterns[0].type, tree.PrimitiveType)

    def test_nested_record_patterns(self):
        found = self.pattern("Line(Point(var a, var b), Point p)")
        self.assertIsInstance(found.patterns[0], tree.RecordPattern)
        self.assertIsInstance(found.patterns[1], tree.TypePattern)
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
                refused(self, text, "parse_pattern")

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
                self.assertIsInstance(found, tree.InstanceOf)
                self.assertEqual(
                    isinstance(
                        found.test, (tree.TypePattern, tree.RecordPattern)
                    ),
                    pattern,
                )

    def test_instanceof_in_a_condition(self):
        found = read("a instanceof String s && s.isEmpty()")
        self.assertIsInstance(found, tree.AndChain)
        self.assertIsInstance(found.operands[0].test, tree.TypePattern)
        refused(self, "a instanceof int i")
        refused(self, "a instanceof")


class Switches(unittest.TestCase):
    def test_an_empty_switch(self):
        found = read("switch (x) { }")
        self.assertIsInstance(found, tree.SwitchExpression)
        self.assertEqual((found.first, found.last, found.cases), (0, 5, ()))
        self.assertIsInstance(found.selector, tree.NameExpression)

    def test_a_switch_where_an_expression_stands(self):
        found = read("switch (x) { default -> 1; } + 2")
        self.assertIsInstance(found, tree.AdditiveChain)
        found = read("f(switch (x) { default -> 1; })")
        self.assertIsInstance(found.arguments[0], tree.SwitchExpression)
        found = read("switch (x) { default -> 1; }.toString()")
        self.assertIsInstance(found, tree.MemberChain)

    def test_arrow_cases(self):
        (found,) = cases("switch (x) { case 1 -> 2; }")
        self.assertTrue(found.is_arrow)
        self.assertFalse(found.is_default)
        self.assertIsNone(found.guard)
        self.assertEqual((found.first, found.last), (5, 9))
        (body,) = found.body
        self.assertIsInstance(body, tree.ExpressionStatement)
        self.assertEqual(len(found.labels), 1)
        self.assertIsInstance(found.labels[0], tree.Literal)

    def test_default(self):
        (found,) = cases("switch (x) { default -> 1; }")
        self.assertTrue(found.is_default)
        self.assertEqual(found.labels, ())
        (found,) = cases("switch (x) { default: ; }".replace(";", "break;", 1))
        self.assertTrue(found.is_default)
        self.assertFalse(found.is_arrow)

    def test_arrow_bodies(self):
        found = cases(
            "switch (x) { case 1 -> { yield; } case 2 -> throw e; "
            "case 3 -> 3; }"
        )
        self.assertIsInstance(found[0].body[0], tree.Block)
        self.assertIsInstance(found[1].body[0], tree.ThrowStatement)
        self.assertIsInstance(found[2].body[0], tree.ExpressionStatement)
        self.assertEqual(found[0].last, found[0].body[0].last)

    def test_a_lambda_as_an_arrow_body(self):
        (found,) = cases("switch (x) { case 1 -> y -> y; }")
        self.assertIsInstance(found.body[0].expression, tree.Lambda)

    def test_colon_cases(self):
        found = cases("switch (x) { case 1: case 2: a; b; default: c; }")
        self.assertEqual([item.is_arrow for item in found], [False] * 3)
        self.assertEqual([len(item.body) for item in found], [0, 2, 1])
        self.assertEqual((found[0].first, found[0].last), (5, 7))
        self.assertEqual((found[1].first, found[1].last), (8, 14))
        self.assertTrue(found[2].is_default)

    def test_many_labels(self):
        (found,) = cases(
            "switch (x) { case 1, 2, A.B, 'c', \"s\", -1, 1 + 2 -> 0; }"
        )
        self.assertEqual(len(found.labels), 7)

    def test_null_and_default_labels(self):
        (found,) = cases("switch (x) { case null -> 0; }")
        self.assertEqual(found.labels[0].kind, "null")
        (found,) = cases("switch (x) { case null, default -> 0; }")
        self.assertIsInstance(found.labels[1], tree.DefaultLabel)
        self.assertEqual((found.labels[1].first, found.labels[1].last), (8, 8))
        self.assertFalse(found.is_default)
        (found,) = cases("switch (x) { case null, default: break; }")
        self.assertEqual(len(found.labels), 2)

    def test_type_and_record_patterns(self):
        found = cases(
            "switch (x) { case String s -> 1; case Point(int a, "
            "var b) -> 2; case final A a -> 3; }"
        )
        self.assertIsInstance(found[0].labels[0], tree.TypePattern)
        self.assertIsInstance(found[1].labels[0], tree.RecordPattern)
        self.assertIsNotNone(found[2].labels[0].modifiers)
        (found,) = cases("switch (x) { case List<String> l: break; }")
        self.assertIsInstance(found.labels[0], tree.TypePattern)

    def test_guards(self):
        (found,) = cases("switch (x) { case String s when s.isEmpty() -> 1; }")
        self.assertIsInstance(found.guard, tree.MemberChain)
        (found,) = cases(
            "switch (x) { case Point(var a, var b) when a > b && b > 0 -> 1; }"
        )
        self.assertIsInstance(found.guard, tree.AndChain)
        (found,) = cases(
            "switch (x) { case String s when s.length() > 1: break; }"
        )
        self.assertFalse(found.is_arrow)
        self.assertIsNotNone(found.guard)

    def test_a_lambda_in_a_guard_argument(self):
        (found,) = cases(
            "switch (x) { case L l when l.any(y -> y > 1) -> 1; }"
        )
        self.assertIsInstance(found.guard.links[0].arguments[0], tree.Lambda)

    def test_a_guard_ends_at_the_arrow(self):
        (found,) = cases("switch (x) { case A a when ok -> 1; }")
        self.assertIsInstance(found.guard, tree.NameExpression)
        (found,) = cases("switch (x) { case A a when p ? q : r -> 1; }")
        self.assertIsInstance(found.guard, tree.Conditional)
        self.assertIsInstance(found.guard.when_false, tree.NameExpression)
        (found,) = cases("switch (x) { case A a when (p) -> 1; }")
        self.assertIsInstance(found.guard, tree.Parenthesized)

    def test_a_label_ends_at_the_arrow(self):
        (found,) = cases("switch (x) { case a ? b : c -> 1; }")
        self.assertIsInstance(found.labels[0], tree.Conditional)
        self.assertIsInstance(found.labels[0].when_false, tree.NameExpression)
        (found,) = cases("switch (x) { case a ? b : c ? d : e -> 1; }")
        self.assertIsInstance(found.labels[0].when_false, tree.Conditional)
        self.assertIsInstance(
            found.labels[0].when_false.when_false, tree.NameExpression
        )
        (found,) = cases("switch (x) { case A -> 1; }")
        self.assertIsInstance(found.labels[0], tree.NameExpression)
        (found,) = cases("switch (x) { case (A) -> 1; }")
        self.assertIsInstance(found.labels[0], tree.Parenthesized)
        (found,) = cases("switch (x) { case (int) c -> 1; }")
        self.assertIsInstance(found.labels[0], tree.Cast)
        (found,) = cases("switch (x) { case a ? b : (c) -> 1; }")
        self.assertIsInstance(found.labels[0].when_false, tree.Parenthesized)

    def test_a_lambda_after_the_arrow_is_read(self):
        (found,) = cases("switch (x) { case a ? b : c -> p ? q : r -> 1; }")
        self.assertIsInstance(found.body[0].expression, tree.Conditional)
        self.assertIsInstance(found.body[0].expression.when_false, tree.Lambda)

    def test_an_expression_label_that_looks_like_a_type(self):
        (found,) = cases("switch (x) { case a < b -> 1; }")
        self.assertIsInstance(found.labels[0], tree.RelationalChain)
        (found,) = cases("switch (x) { case A.B.C -> 1; }")
        self.assertIsInstance(found.labels[0], tree.MemberChain)
        (found,) = cases(
            "switch (x) { case a[0] -> 1; }".replace("a[0]", "a.b")
        )
        self.assertIsInstance(found.labels[0], tree.MemberChain)

    def test_a_switch_statement_shape(self):
        parser = grammar("switch (x) { case 1 -> 2; }")
        found = parser.parse_switch(tree.SwitchStatement)
        self.assertIsInstance(found, tree.SwitchStatement)
        self.assertEqual(parser.pos, len(parser.tokens))

    def test_nested_switches(self):
        (found,) = cases(
            "switch (x) { case 1 -> switch (y) { default -> 2; }; }"
        )
        self.assertIsInstance(found.body[0].expression, tree.SwitchExpression)

    def test_a_switch_in_a_selector(self):
        found = read("switch (switch (a) { default -> b; }) { default -> 1; }")
        self.assertIsInstance(found.selector, tree.SwitchExpression)

    def test_refused(self):
        for text in (
            "switch",
            "switch x { }",
            "switch (x)",
            "switch (x) {",
            "switch () { }",
            "switch (x) { case }",
            "switch (x) { case -> 1; }",
            "switch (x) { case 1 }",
            "switch (x) { case 1 -> 1 }",
            "switch (x) { case 1 -> ; }",
            "switch (x) { case 1 -> 1; case 2: a; }",
            "switch (x) { case 1: a; case 2 -> 1; }",
            "switch (x) { 1 -> 1; }",
            "switch (x) { default }",
            "switch (x) { default; }",
            "switch (x) { case default -> 1; }",
            "switch (x) { case 1, default -> 1; }",
            "switch (x) { case null, default, 1 -> 1; }",
            "switch (x) { case 1, -> 1; }",
            "switch (x) { case 1 when a -> 1; }",
            "switch (x) { case A a when -> 1; }",
            "switch (x) { case A a, B b -> 1; }",
            "switch (x) { case 1, A a -> 1; }",
            "switch (x) { case A a, 1 -> 1; }",
            "switch (x) { case int i -> 1; }",
            "switch (x) { case A a: a",
            "switch (x) { case 1 -> 1; ",
            "switch (x) { default -> 1; default -> 2 }",
            "switch (x) { case 1: a }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Limits(unittest.TestCase):
    def levels(self, open_text, close_text, inner, count):
        return open_text * count + inner + close_text * count

    def test_lambdas_at_the_limit(self):
        for count, ok in ((64, True), (65, False)):
            text = "x -> " * (count - 1) + "x -> 1"
            with self.subTest(count=count):
                if ok:
                    read(text)
                else:
                    refused(self, text, kind="nesting")

    def test_bracketed_lambdas_at_the_limit(self):
        read("(a) -> " * 64 + "1")
        refused(self, "(a) -> " * 65 + "1", kind="nesting")

    def test_switches_cost_two_levels_each(self):
        for count, ok in ((32, True), (33, False)):
            text = "switch (x) { default -> " * count + "1" + "; }" * count
            with self.subTest(count=count):
                if ok:
                    read(text)
                else:
                    refused(self, text, kind="nesting")

    def test_record_patterns_at_the_limit(self):
        read("P(" * 64 + "int a" + ")" * 64, "parse_pattern")
        refused(
            self, "P(" * 65 + "int a" + ")" * 65, "parse_pattern", "nesting"
        )

    def test_a_flat_run_of_cases_and_parameters(self):
        found = read("switch (x) {" + " case 1 -> 1;" * 3000 + " }")
        self.assertEqual(len(found.cases), 3000)
        found = read("(" + ", ".join(["a"] * 3000) + ") -> 1")
        self.assertEqual(len(found.parameters), 3000)
        found = read(
            "switch (x) { case " + ", ".join(["1"] * 3000) + " -> 1; }"
        )
        self.assertEqual(len(found.cases[0].labels), 3000)


class Random(unittest.TestCase):
    WORDS = (
        "switch",
        "case",
        "default",
        "when",
        "null",
        "->",
        ":",
        "::",
        "(",
        ")",
        "{",
        "}",
        "x",
        "A",
        "int",
        ",",
        ";",
        "final",
        "new",
        "<",
        ">",
        "?",
        "instanceof",
        "...",
        "1",
        "throw",
        "@",
    )

    def test_a_tree_or_the_named_refusal(self):
        generator = random.Random(2024)
        for _ in range(1500):
            text = " ".join(
                generator.choice(self.WORDS)
                for _ in range(generator.randint(1, 14))
            )
            parser = grammar(text)
            try:
                parser.parse_expression()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"))
