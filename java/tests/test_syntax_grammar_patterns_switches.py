# python-kind: test
"""The grammar of switches: cases, labels, guards, limits and random."""

import random
import unittest

from javacheck.syntax import tree_exprs, tree_stmts, tree_types
from javacheck.syntax.cursor import RefusalError
from tests.test_patterns import grammar, read, refused
from tests.test_syntax_grammar_patterns import cases


class Switches(unittest.TestCase):
    def test_an_empty_switch(self):
        found = read("switch (x) { }")
        self.assertIsInstance(found, tree_stmts.SwitchExpression)
        self.assertEqual((found.first, found.last, found.cases), (0, 5, ()))
        self.assertIsInstance(found.selector, tree_exprs.NameExpression)

    def test_a_switch_where_an_expression_stands(self):
        found = read("switch (x) { default -> 1; } + 2")
        self.assertIsInstance(found, tree_exprs.AdditiveChain)
        found = read("f(switch (x) { default -> 1; })")
        self.assertIsInstance(found.arguments[0], tree_stmts.SwitchExpression)
        found = read("switch (x) { default -> 1; }.toString()")
        self.assertIsInstance(found, tree_exprs.MemberChain)

    def test_arrow_cases(self):
        (found,) = cases("switch (x) { case 1 -> 2; }")
        self.assertTrue(found.is_arrow)
        self.assertFalse(found.is_default)
        self.assertIsNone(found.guard)
        self.assertEqual((found.first, found.last), (5, 9))
        (body,) = found.body
        self.assertIsInstance(body, tree_stmts.ExpressionStatement)
        self.assertEqual(len(found.labels), 1)
        self.assertIsInstance(found.labels[0], tree_exprs.Literal)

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
        self.assertIsInstance(found[0].body[0], tree_stmts.Block)
        self.assertIsInstance(found[1].body[0], tree_stmts.ThrowStatement)
        self.assertIsInstance(found[2].body[0], tree_stmts.ExpressionStatement)
        self.assertEqual(found[0].last, found[0].body[0].last)

    def test_a_lambda_as_an_arrow_body(self):
        (found,) = cases("switch (x) { case 1 -> y -> y; }")
        self.assertIsInstance(found.body[0].expression, tree_exprs.Lambda)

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
        self.assertIsInstance(found.labels[1], tree_stmts.DefaultLabel)
        self.assertEqual((found.labels[1].first, found.labels[1].last), (8, 8))
        self.assertFalse(found.is_default)
        (found,) = cases("switch (x) { case null, default: break; }")
        self.assertEqual(len(found.labels), 2)


class SwitchLabels(unittest.TestCase):
    def test_type_and_record_patterns(self):
        found = cases(
            "switch (x) { case String s -> 1; case Point(int a, "
            "var b) -> 2; case final A a -> 3; }"
        )
        self.assertIsInstance(found[0].labels[0], tree_types.TypePattern)
        self.assertIsInstance(found[1].labels[0], tree_types.RecordPattern)
        self.assertIsNotNone(found[2].labels[0].modifiers)
        (found,) = cases("switch (x) { case List<String> l: break; }")
        self.assertIsInstance(found.labels[0], tree_types.TypePattern)

    def test_guards(self):
        (found,) = cases("switch (x) { case String s when s.isEmpty() -> 1; }")
        self.assertIsInstance(found.guard, tree_exprs.MemberChain)
        (found,) = cases(
            "switch (x) { case Point(var a, var b) when a > b && b > 0 -> 1; }"
        )
        self.assertIsInstance(found.guard, tree_exprs.AndChain)
        (found,) = cases(
            "switch (x) { case String s when s.length() > 1: break; }"
        )
        self.assertFalse(found.is_arrow)
        self.assertIsNotNone(found.guard)

    def test_a_lambda_in_a_guard_argument(self):
        (found,) = cases(
            "switch (x) { case L l when l.any(y -> y > 1) -> 1; }"
        )
        self.assertIsInstance(
            found.guard.links[0].arguments[0], tree_exprs.Lambda
        )

    def test_a_guard_ends_at_the_arrow(self):
        (found,) = cases("switch (x) { case A a when ok -> 1; }")
        self.assertIsInstance(found.guard, tree_exprs.NameExpression)
        (found,) = cases("switch (x) { case A a when p ? q : r -> 1; }")
        self.assertIsInstance(found.guard, tree_exprs.Conditional)
        self.assertIsInstance(
            found.guard.when_false, tree_exprs.NameExpression
        )
        (found,) = cases("switch (x) { case A a when (p) -> 1; }")
        self.assertIsInstance(found.guard, tree_exprs.Parenthesized)

    def test_a_label_ends_at_the_arrow(self):
        (found,) = cases("switch (x) { case a ? b : c -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.Conditional)
        self.assertIsInstance(
            found.labels[0].when_false, tree_exprs.NameExpression
        )
        (found,) = cases("switch (x) { case a ? b : c ? d : e -> 1; }")
        self.assertIsInstance(
            found.labels[0].when_false, tree_exprs.Conditional
        )
        self.assertIsInstance(
            found.labels[0].when_false.when_false, tree_exprs.NameExpression
        )
        (found,) = cases("switch (x) { case A -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.NameExpression)
        (found,) = cases("switch (x) { case (A) -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.Parenthesized)
        (found,) = cases("switch (x) { case (int) c -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.Cast)
        (found,) = cases("switch (x) { case a ? b : (c) -> 1; }")
        self.assertIsInstance(
            found.labels[0].when_false, tree_exprs.Parenthesized
        )

    def test_a_lambda_after_the_arrow_is_read(self):
        (found,) = cases("switch (x) { case a ? b : c -> p ? q : r -> 1; }")
        self.assertIsInstance(found.body[0].expression, tree_exprs.Conditional)
        self.assertIsInstance(
            found.body[0].expression.when_false, tree_exprs.Lambda
        )

    def test_an_expression_label_that_looks_like_a_type(self):
        (found,) = cases("switch (x) { case a < b -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.RelationalChain)
        (found,) = cases("switch (x) { case A.B.C -> 1; }")
        self.assertIsInstance(found.labels[0], tree_exprs.MemberChain)
        (found,) = cases(
            "switch (x) { case a[0] -> 1; }".replace("a[0]", "a.b")
        )
        self.assertIsInstance(found.labels[0], tree_exprs.MemberChain)

    def test_a_switch_statement_shape(self):
        parser = grammar("switch (x) { case 1 -> 2; }")
        found = parser.parse_switch(tree_stmts.SwitchStatement)
        self.assertIsInstance(found, tree_stmts.SwitchStatement)
        self.assertEqual(parser.pos, len(parser.tokens))

    def test_nested_switches(self):
        (found,) = cases(
            "switch (x) { case 1 -> switch (y) { default -> 2; }; }"
        )
        self.assertIsInstance(
            found.body[0].expression, tree_stmts.SwitchExpression
        )

    def test_a_switch_in_a_selector(self):
        found = read("switch (switch (a) { default -> b; }) { default -> 1; }")
        self.assertIsInstance(found.selector, tree_stmts.SwitchExpression)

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
                refused(text)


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
                    refused(text, kind="nesting")

    def test_bracketed_lambdas_at_the_limit(self):
        read("(a) -> " * 64 + "1")
        refused("(a) -> " * 65 + "1", kind="nesting")

    def test_switches_cost_two_levels_each(self):
        for count, ok in ((32, True), (33, False)):
            text = "switch (x) { default -> " * count + "1" + "; }" * count
            with self.subTest(count=count):
                if ok:
                    read(text)
                else:
                    refused(text, kind="nesting")

    def test_record_patterns_at_the_limit(self):
        read("P(" * 64 + "int a" + ")" * 64, "parse_pattern")
        refused("P(" * 65 + "int a" + ")" * 65, "parse_pattern", "nesting")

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
