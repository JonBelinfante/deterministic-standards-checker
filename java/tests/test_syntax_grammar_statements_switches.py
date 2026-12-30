# python-kind: test
"""The grammar of statements: switch, spans, limits and random text."""

import itertools
import random
import unittest

from javacheck.syntax import tree_base, tree_stmts
from javacheck.syntax.cursor import RefusalError
from tests.test_statements import grammar, read, refused


def without_braces(opener, count):
    """A statement of nested bodies that have no braces of their own.

    Args:
        opener: The start of each level, such as `if (a) `.
        count: The number of levels.

    Returns:
        The Java text of the statement.
    """
    if opener.startswith("synchronized"):
        return opener * count + "i++;" + " }" * count
    tail = " while (a);" if opener == "do " else ""
    return opener * count + "i++;" + tail * count


def drop_up_to(words, rng, most):
    """Remove one to this many words, each at a random place.

    Args:
        words: The list of words, which is changed.
        rng: The random generator that picks the places.
        most: The most words to remove; at least one is removed.
    """
    for _ in range(rng.randint(1, most)):
        words.pop(rng.randrange(len(words)))


class Switches(unittest.TestCase):
    def test_colon_cases(self):
        found = read("switch (x) { case 1: a(); b(); break; default: c(); }")
        self.assertIsInstance(found, tree_stmts.SwitchStatement)
        self.assertEqual(len(found.cases), 2)
        self.assertEqual(len(found.cases[0].body), 3)
        self.assertTrue(found.cases[1].is_default)

    def test_arrow_cases(self):
        found = read(
            "switch (x) { case 1 -> a(); case 2, 3 -> { b(); } "
            "default -> throw new E(); }"
        )
        self.assertEqual(
            [type(case.body[0]).__name__ for case in found.cases],
            ["ExpressionStatement", "Block", "ThrowStatement"],
        )

    def test_declarations_and_labels_in_a_colon_case(self):
        found = read(
            "switch (x) { case 1: int y = 1; class C { } a: b(); yield z; }"
        )
        kinds = [type(node).__name__ for node in found.cases[0].body]
        self.assertEqual(
            kinds,
            [
                "LocalVariableStatement",
                "LocalClassStatement",
                "LabeledStatement",
                "YieldStatement",
            ],
        )

    def test_patterns_and_guards(self):
        found = read(
            "switch (o) { case A a when a.f() -> 1; case B(int b) "
            "-> 2; default -> 3; }".replace("1;", "g();")
            .replace("2;", "h();")
            .replace("3;", "i();")
        )
        self.assertEqual(len(found.cases), 3)
        self.assertIsNotNone(found.cases[0].guard)

    def test_a_switch_in_a_switch_and_after_a_statement(self):
        found = read(
            "{ a(); switch (x) { case 1: switch (y) { default: } } b(); }"
        )
        self.assertEqual(len(found.statements), 3)

    def test_the_switch_ends_the_statement(self):
        refused("switch (x) { }.f();")
        refused("switch (x) { default: } b")
        self.assertIsInstance(
            read("switch (x) { }"), tree_stmts.SwitchStatement
        )

    def test_refused(self):
        for text in (
            "switch (x) { case 1: a(); default -> b(); }",
            "switch x { }",
            "switch (x)",
            "switch () { }",
            "switch (x) { case: }",
            "switch (x) { a(); }",
            "switch (x) { case 1 -> 1 + 2; }",
        ):
            with self.subTest(text=text):
                refused(text)


class Spans(unittest.TestCase):
    def test_every_statement_starts_and_ends_on_its_tokens(self):
        for text in (
            "{ }",
            ";",
            "a = 1;",
            "int x;",
            "class C { }",
            "if (a) b();",
            "while (a) ;",
            "do ; while (a);",
            "for (;;) ;",
            "for (a b : c) ;",
            "a: ;",
            "return;",
            "break;",
            "continue;",
            "throw a;",
            "assert a;",
            "yield 1;",
            "synchronized (a) { }",
            "try { } finally { }",
            "switch (a) { }",
        ):
            with self.subTest(text=text):
                parser = grammar(text)
                found = parser.parse_block_statement()
                self.assertEqual(
                    (found.first, found.last), (0, len(parser.tokens) - 1)
                )


class Limits(unittest.TestCase):
    def test_blocks(self):
        for count, ok in ((64, True), (65, False)):
            text = "{" * count + "}" * count
            with self.subTest(count=count):
                if ok:
                    self.assertIsInstance(read(text), tree_stmts.Block)
                else:
                    refused(text, kind="nesting")

    def test_bodies_without_braces(self):
        openers = (
            "if (a) ",
            "while (a) ",
            "for (;;) ",
            "do ",
            "x: ",
            "synchronized (a) { ",
        )
        for opener, (count, ok) in itertools.product(
            openers, ((64, True), (65, False))
        ):
            text = without_braces(opener, count)
            with self.subTest(opener=opener, count=count):
                if ok:
                    read(text)
                else:
                    refused(text, kind="nesting")

    def test_mixed_levels_at_the_limit(self):
        # The levels: block, if body, while body, for body, label body
        # (a block), try block, synchronized block, switch braces, case
        # body.
        text = (
            "{ if (a) while (b) for (;;) x: { try { synchronized (c) { switch "
            "(d) { "
            "default: i++; } } } finally { } } }"
        )
        self.assertIsInstance(read(text), tree_stmts.Block)

    def test_a_header_adds_a_level_of_its_own(self):
        deep = "(" * 63 + "a" + ")" * 63
        read(f"if ({deep}) ;")
        refused(f"if (({deep})) ;", kind="nesting")

    def test_long_flat_runs(self):
        read("{" + "a();" * 5000 + "}")
        read("{" + "int x;" * 5000 + "}")
        read("switch (a) {" + "case 1: b(); " * 3000 + "}")

    def test_a_deep_block_inside_deep_other_levels_does_not_overflow(self):
        text = "{" * 30 + "if (a) " * 20 + "{ i++; }" + "}" * 30
        read(text)


class Random(unittest.TestCase):
    WORDS = (
        "if",
        "else",
        "while",
        "do",
        "for",
        "try",
        "catch",
        "finally",
        "switch",
        "case",
        "default",
        "return",
        "break",
        "continue",
        "throw",
        "assert",
        "yield",
        "var",
        "record",
        "class",
        "enum",
        "interface",
        "final",
        "static",
        "synchronized",
        "int",
        "a",
        "b",
        "c",
        "(",
        ")",
        "{",
        "}",
        "[",
        "]",
        ";",
        ":",
        ",",
        "=",
        "->",
        "<",
        ">",
        ".",
        "+",
        "++",
        "1",
        '"s"',
        "new",
        "this",
        "|",
        "@",
        "when",
        "null",
        "?",
    )

    def test_only_a_tree_or_the_named_refusal(self):
        rng = random.Random(8)
        for _ in range(3000):
            text = " ".join(
                rng.choice(self.WORDS) for _ in range(rng.randint(0, 24))
            )
            parser = grammar(text)
            try:
                found = parser.parse_block_statement()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"), text)
            else:
                self.assertIsInstance(found, tree_base.Node, text)
                self.assertLess(found.last, len(parser.tokens), text)
                self.assertLessEqual(found.first, found.last, text)

    def test_a_mutated_statement_never_escapes_the_refusal(self):
        base = (
            "try ( A a = f ( ) ) { for ( int i = 0 ; i < n ; i ++ ) { if ( a )"
            " b ( ) ; "
            "else yield x ; } } catch ( B | C e ) { switch ( x ) { case 1 : y "
            "( ) ; } }"
        ).split()
        rng = random.Random(81)
        for _ in range(1500):
            words = list(base)
            drop_up_to(words, rng, 3)
            parser = grammar(" ".join(words))
            try:
                parser.parse_block_statement()
            except RefusalError as refusal:
                self.assertEqual(refusal.kind, "syntax")
