# python-kind: test
"""The lexer: separators, operators and the greater-than signs."""

import unittest

from javacheck.syntax.lexer import lex
from tests.test_syntax_lexer import kinds, lex_one


OPERATORS = (
    "=",
    "<",
    "!",
    "~",
    "?",
    ":",
    "->",
    "==",
    "<=",
    ">=",
    "!=",
    "&&",
    "||",
    "++",
    "--",
    "+",
    "-",
    "*",
    "/",
    "&",
    "|",
    "^",
    "%",
    "<<",
    "+=",
    "-=",
    "*=",
    "/=",
    "&=",
    "|=",
    "^=",
    "%=",
    "<<=",
    ">>=",
    ">>>=",
)


class Symbols(unittest.TestCase):
    def test_separators(self):
        for text in (
            "(",
            ")",
            "{",
            "}",
            "[",
            "]",
            ";",
            ",",
            ".",
            "...",
            "@",
            "::",
        ):
            with self.subTest(text=text):
                token = lex_one(text)
                self.assertEqual((token.kind, token.text), ("sep", text))

    def test_operators(self):
        for text in OPERATORS:
            with self.subTest(text=text):
                token = lex_one(text)
                self.assertEqual((token.kind, token.text), ("op", text))

    def test_longest_match(self):
        self.assertEqual(
            [token.text for token in lex("a<<=b->c::d...e").tokens],
            ["a", "<<=", "b", "->", "c", "::", "d", "...", "e"],
        )
        self.assertEqual(
            [token.text for token in lex("a>==b").tokens],
            ["a", ">=", "=", "b"],
        )

    def test_a_dot_not_followed_by_a_digit_is_a_separator(self):
        self.assertEqual(kinds(".a"), [("sep", "."), ("ident", "a")])

    def test_a_lone_hash_is_a_lexical_error(self):
        for text in ("#", "`", "\\", "a \\ b"):
            with self.subTest(text=text):
                self.assertEqual(lex(text).error, "lexical")


class Greater(unittest.TestCase):
    def test_a_run_of_greater_signs_is_single_tokens(self):
        tokens = lex("a>>>b").tokens
        self.assertEqual(
            [token.text for token in tokens], ["a", ">", ">", ">", "b"]
        )
        self.assertEqual(
            [token.adjacent for token in tokens],
            [False, True, True, True, False],
        )

    def test_a_space_breaks_adjacency(self):
        tokens = lex("> >").tokens
        self.assertEqual([token.adjacent for token in tokens], [False, False])

    def test_a_comment_breaks_adjacency(self):
        for text in ("> /**/ >", ">/**/>", ">// x\n>"):
            with self.subTest(text=text):
                self.assertFalse(lex(text).tokens[0].adjacent)

    def test_the_last_greater_sign_of_the_text_is_not_adjacent(self):
        self.assertFalse(lex(">").tokens[0].adjacent)

    def test_greater_then_another_token_is_adjacent(self):
        self.assertTrue(lex(">)").tokens[0].adjacent)
        self.assertIs(lex("> ").tokens[0].adjacent, False)

    def test_other_tokens_are_never_adjacent(self):
        self.assertFalse(lex("a>b").tokens[0].adjacent)
        self.assertFalse(lex("<<").tokens[0].adjacent)

    def test_ge_and_shift_assign_are_whole(self):
        self.assertEqual(
            [token.text for token in lex("a>=b").tokens], ["a", ">=", "b"]
        )
        self.assertEqual(
            [token.text for token in lex("a>>>=b").tokens], ["a", ">>>=", "b"]
        )

    def test_an_escaped_greater_sign_is_adjacent(self):
        tokens = lex(">\\u003e").tokens
        self.assertEqual([token.text for token in tokens], [">", ">"])
        self.assertTrue(tokens[0].adjacent)
