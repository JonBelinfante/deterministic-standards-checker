# python-kind: test
"""The grammar of creators and types, the limits of nesting and size."""

import contextlib
import random
import unittest

from javacheck.syntax import tree_base, tree_exprs, tree_stmts, tree_types
from javacheck.syntax.cursor import NESTING_LIMIT, RefusalError
from javacheck.syntax.lexer import lex
from tests.test_expressions import Grammar, grammar, read, refused


class Types(unittest.TestCase):
    def test_class_literals(self):
        for text, _ in (
            ("String.class", 1),
            ("a.b.C.class", 1),
            ("int.class", 0),
            ("int[].class", 0),
            ("String[].class", 0),
            ("void.class", 0),
            ("a.B[][].class", 0),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_exprs.MemberChain)
                self.assertIsInstance(found.links[-1], tree_exprs.KeywordLink)
                self.assertEqual(found.links[-1].word, "class")
                self.assertEqual(found.last, found.links[-1].last)

    def test_class_literal_refuses(self):
        for text in (
            "List<String>.class",
            "int",
            "int.foo",
            "int + 1",
            "void",
            "void::m",
            "void.x",
            "int[]",
            "a.b[].c",
            "List<String>",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_method_references(self):
        for text in (
            "a::b",
            "a.b::c",
            "this::m",
            "super::m",
            "f()::m",
            "int[]::new",
            "String[]::new",
            "List<String>::new",
            "Map.Entry<K, V>::m",
            "A::<T>m",
            "(a)::m",
            "a[0]::m",
            "Outer.super::m",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree_exprs.MethodReference)
                self.assertEqual(
                    (found.first, found.last),
                    (0, len(grammar(text).tokens) - 1),
                )
        self.assertIsInstance(read("int[]::new").target, tree_types.ArrayType)
        self.assertIsInstance(
            read("this::m").target, tree_exprs.ThisExpression
        )

    def test_a_type_that_is_not_a_target_is_an_expression(self):
        self.assertIsInstance(read("a[0]"), tree_exprs.MemberChain)
        self.assertIsInstance(read("a < b"), tree_exprs.RelationalChain)
        self.assertIsInstance(read("a<b>c"), tree_exprs.RelationalChain)


class Creators(unittest.TestCase):
    def test_a_class_creation(self):
        found = read("new A()")
        self.assertIsInstance(found, tree_exprs.ClassCreation)
        self.assertEqual((found.first, found.last, found.body), (0, 3, None))
        self.assertEqual(read("new a.b.C(1, 2)").arguments[1].kind, "int")

    def test_generic_and_diamond(self):
        found = read("new A<B, C<D>>()")
        self.assertEqual(len(found.type.segments[0].arguments), 2)
        found = read("new A<>()")
        self.assertEqual(found.type.segments[0].arguments, ())
        found = read("new <T> A<>()")
        self.assertEqual(len(found.type_arguments), 1)
        refused("new A<>")
        refused("new A<,>()")

    def test_an_anonymous_class(self):
        found = read("new A() {}")
        self.assertEqual((found.body, found.last), ((), 5))
        found = read("new A() {}.b()")
        self.assertEqual(len(found.links), 1)
        refused("new A() {")

    def test_an_annotated_creation(self):
        found = read("new @A B()")
        self.assertIsInstance(found, tree_exprs.ClassCreation)

    def test_creation_refuses(self):
        for text in (
            "new",
            "new A",
            "new int()",
            "new 1()",
            "new (a)",
            "new A(",
            "new int",
            "new <T> int[3]",
            "new <T> int[]{}",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_size_may_have_annotations_before_its_bracket(self):
        # JLS 15.10.1: DimExpr is {Annotation} [ Expression ].
        found = read("new int @A [3] @B [4] @C []")
        self.assertEqual((len(found.sizes), found.dimensions), (2, 3))
        self.assertEqual(read("new a.B @A [n]").dimensions, 1)
        for text in (
            "new int @A []",
            "new int @A [3",
            "new int[3] @A",
            "new int @A [3 +]",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_array_with_sizes(self):
        found = read("new int[3]")
        self.assertIsInstance(found, tree_exprs.ArrayCreation)
        self.assertEqual(
            (len(found.sizes), found.dimensions, found.initializer),
            (1, 1, None),
        )
        self.assertIsInstance(found.element, tree_types.PrimitiveType)
        found = read("new int[3][a + 1][]")
        self.assertEqual((len(found.sizes), found.dimensions), (2, 3))
        found = read("new String[2][][]")
        self.assertEqual((len(found.sizes), found.dimensions), (1, 3))
        found = read("new List<?>[3]")
        self.assertIsInstance(found.element, tree_types.ClassType)
        found = read("new a.B[n]")
        self.assertEqual(found.dimensions, 1)
        self.assertEqual((found.first, found.last), (0, 6))

    def test_array_with_initialiser(self):
        found = read("new int[] {1, 2}")
        self.assertEqual(
            (found.sizes, found.dimensions, len(found.initializer.elements)),
            ((), 1, 2),
        )
        found = read("new int[][] {{1}, {2, 3,}, {}}")
        self.assertEqual(found.dimensions, 2)
        self.assertEqual(len(found.initializer.elements), 3)
        self.assertIsInstance(
            found.initializer.elements[0], tree_exprs.ArrayInitializer
        )
        self.assertEqual((found.first, found.last), (0, 20))

    def test_array_creation_refuses(self):
        for text in (
            "new int[]",
            "new int[][3]",
            "new int[3]{}",
            "new int[3][]{1}",
            "new int[3][][4]",
            "new int[",
            "new int[3",
            "new A[]()",
            "new int[] {",
            "new int[]{1 2}",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_a_creation_is_followed_by_links(self):
        found = read("new int[3].length")
        self.assertIsInstance(found.links[0], tree_exprs.FieldLink)
        found = read("new int[] {1}[0]")
        self.assertIsInstance(found.root, tree_exprs.ArrayCreation)
        self.assertIsInstance(found.links[0], tree_exprs.IndexLink)
        found = read("new A().b().c")
        self.assertEqual(len(found.links), 2)

    def test_array_initialiser_alone(self):
        parser = grammar("{1, {2}, x -> y,}")
        found = parser.parse_array_initializer()
        self.assertEqual(
            (len(found.elements), parser.pos), (3, len(parser.tokens))
        )
        self.assertEqual(
            (found.first, found.last), (0, len(parser.tokens) - 1)
        )
        found = read("{,}", "parse_array_initializer")
        self.assertEqual(found.elements, ())
        found = read("{}", "parse_array_initializer")
        self.assertEqual(found.elements, ())
        refused("{,,}", "parse_array_initializer")
        refused("{1", "parse_array_initializer")
        refused("1", "parse_array_initializer")

    def test_variable_initialiser(self):
        self.assertIsInstance(
            read("{1}", "parse_variable_initializer"),
            tree_exprs.ArrayInitializer,
        )
        self.assertIsInstance(
            read("1 + 2", "parse_variable_initializer"),
            tree_exprs.AdditiveChain,
        )


class Switches(unittest.TestCase):
    def test_a_switch_expression_is_a_primary(self):
        found = read("switch (a) {}")
        self.assertIsInstance(found, tree_stmts.SwitchExpression)
        found = read("switch (a) {}.b")
        self.assertIsInstance(found, tree_exprs.MemberChain)
        self.assertIsInstance(
            read("1 + switch (a) {}"), tree_exprs.AdditiveChain
        )


class Nesting(unittest.TestCase):
    """Each recursive form passes at 64 levels and is refused at 65."""

    def forms(self):
        return {
            "bracket": lambda depth: "(" * depth + "x" + ")" * depth,
            "call": lambda depth: "f(" * depth + "x" + ")" * depth,
            "call link": lambda depth: "a.f(" * depth + "x" + ")" * depth,
            "index": lambda depth: "a[" * depth + "0" + "]" * depth,
            "creation": lambda depth: "new A(" * depth + ")" * depth,
            "initialiser": lambda depth: "new int"
            + "[]" * depth
            + "{" * depth
            + "}" * depth,
            "conditional true": lambda depth: "a ? " * depth
            + "b"
            + " : c" * depth,
            "conditional false": lambda depth: "a ? b : " * depth + "c",
            "size": lambda depth: "new int[" * depth + "1" + "]" * depth,
            "this call": lambda depth: "this(" * depth + ")" * depth,
            "qualified call": lambda depth: "a.super(" * depth + ")" * depth,
            "type": lambda depth: "("
            + "A<" * depth
            + "B"
            + ">" * depth
            + ") x",
        }

    def test_sixty_four_levels_pass(self):
        for name, make in self.forms().items():
            with self.subTest(form=name):
                read(make(NESTING_LIMIT))

    def test_one_more_level_is_refused_as_nesting(self):
        for name, make in self.forms().items():
            if name == "type":
                continue
            with self.subTest(form=name):
                refused(make(NESTING_LIMIT + 1), kind="nesting")

    def test_a_cast_to_a_type_nested_too_deep_is_a_bracket_that_fails(self):
        refused(self.forms()["type"](NESTING_LIMIT + 1))

    def test_a_comparison_run_is_not_a_type_and_is_not_refused_as_nesting(
        self,
    ):
        found = read("a" + " < b" * 150)
        self.assertEqual(len(found.operands), 151)
        found = read("a" + "<b" * 150)
        self.assertEqual(len(found.operands), 151)

    def test_sixty_four_levels_pass_from_deep_in_the_stack(self):
        def descend(depth):
            if depth == 0:
                return read("(" * NESTING_LIMIT + "x" + ")" * NESTING_LIMIT)
            return descend(depth - 1)

        descend(60)


class Limits(unittest.TestCase):
    def test_ten_thousand_terms_of_a_concatenation(self):
        found = read("a" + " + b" * 10000)
        self.assertIsInstance(found, tree_exprs.AdditiveChain)
        self.assertEqual(len(found.operands), 10001)

    def test_ten_thousand_calls_in_a_chain(self):
        found = read("a" + ".b()" * 10000)
        self.assertIsInstance(found, tree_exprs.MemberChain)
        self.assertEqual(len(found.links), 10000)

    def test_ten_thousand_operators_and_assignments(self):
        self.assertIsInstance(
            read("!" * 10000 + "a"), tree_exprs.PrefixExpression
        )
        self.assertIsInstance(read("(A)" * 10000 + "a"), tree_exprs.Cast)
        self.assertIsInstance(
            read("a++" + "++" * 5000), tree_exprs.PostfixExpression
        )
        self.assertIsInstance(
            read("a = " * 10000 + "b"), tree_exprs.Assignment
        )
        self.assertIsInstance(
            read("a < b " * 1 + "&& c" * 10000), tree_exprs.AndChain
        )

    def test_a_deep_tree_is_compared_without_recursion(self):
        self.assertEqual(read("!" * 10000 + "a"), read("!" * 10000 + "a"))
        self.assertNotEqual(
            read("a = " * 10000 + "b"), read("a = " * 10000 + "1")
        )

    def test_tick_polls_the_deadline_in_a_long_scan(self):
        seen = []
        lexed = lex("(" * 63 + "x" + ")" * 63)
        parser = Grammar(lexed.tokens, poll=seen.append)
        parser.parse_expression()
        self.assertTrue(seen)


class Random(unittest.TestCase):
    PIECES = (
        "a",
        "1",
        "(",
        ")",
        "[",
        "]",
        "{",
        "}",
        ".",
        ",",
        "+",
        "-",
        "!",
        "?",
        ":",
        "=",
        "<",
        ">",
        "new",
        "int",
        "this",
        "super",
        "->",
        "::",
        "instanceof",
        "class",
        "@",
        "&",
        "++",
        "x",
        "f",
        ";",
        '"s"',
    )

    def test_only_a_tree_or_a_refusal(self):
        rng = random.Random(2024)
        for _ in range(3000):
            text = " ".join(
                rng.choice(self.PIECES) for _ in range(rng.randrange(1, 14))
            )
            lexed = lex(text)
            if lexed.error is not None:
                continue
            parser = Grammar(lexed.tokens)
            try:
                found = parser.parse_expression()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"))
                continue
            self.assertIsInstance(found, tree_base.Node)
            self.assertLess(found.last, len(parser.tokens))
            self.assertLessEqual(parser.pos, len(parser.tokens))

    def test_a_tree_covers_what_was_read(self):
        rng = random.Random(7)
        for _ in range(2000):
            text = " ".join(
                rng.choice(self.PIECES) for _ in range(rng.randrange(1, 10))
            )
            lexed = lex(text)
            if lexed.error is not None:
                continue
            parser = Grammar(lexed.tokens)
            found = None
            with contextlib.suppress(RefusalError):
                found = parser.parse_expression()
            if found is None:
                continue
            self.assertEqual((found.first, found.last), (0, parser.pos - 1))
