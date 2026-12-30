# python-kind: test
"""The lexer: comments, control characters, escapes and its results."""

import random
import unittest

from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import TOKEN_KINDS
from tests.test_syntax_lexer import kinds, lex_one


class Comments(unittest.TestCase):
    def test_kinds(self):
        text = "// a\n/// b\n/* c */\n/** d */\n/**/\n/***/\n/** */"
        result = lex(text)
        self.assertEqual(
            [(comment.kind, comment.text) for comment in result.comments],
            [
                ("line", "// a"),
                ("line", "/// b"),
                ("block", "/* c */"),
                ("javadoc", "/** d */"),
                ("block", "/**/"),
                ("javadoc", "/***/"),
                ("javadoc", "/** */"),
            ],
        )
        self.assertEqual(result.tokens, ())

    def test_a_line_comment_ends_at_cr_or_lf(self):
        for end in ("\n", "\r", "\r\n"):
            result = lex("a // x" + end + "b")
            self.assertEqual(result.comments[0].text, "// x")
            self.assertEqual(
                [token.text for token in result.tokens], ["a", "b"]
            )

    def test_a_line_comment_may_end_the_text(self):
        self.assertEqual(lex("// x").comments[0].end, 4)

    def test_a_block_comment_spans_lines(self):
        result = lex("/* a\n b */ c")
        self.assertEqual(result.comments[0].text, "/* a\n b */")
        self.assertEqual(result.tokens[0].start, 11)

    def test_comment_markers_in_a_string_are_text(self):
        result = lex('"// x /* y */"')
        self.assertEqual(result.comments, ())
        self.assertEqual(len(result.tokens), 1)

    def test_a_slash_is_an_operator_otherwise(self):
        self.assertEqual(
            kinds("a/b/=c"),
            [
                ("ident", "a"),
                ("op", "/"),
                ("ident", "b"),
                ("op", "/="),
                ("ident", "c"),
            ],
        )

    def test_an_unclosed_block_comment_is_lexical(self):
        for text in ("/*", "/* x", "/**", "/*/"):
            with self.subTest(text=text):
                self.assertEqual(lex(text).error, "lexical")

    def test_control_characters_are_allowed_inside_comments_and_literals(self):
        for text in ("// \x00\x9f\x7f", "/* \x01 */", '"\x01\x85"', "'\x7f'"):
            with self.subTest(text=text):
                self.assertIsNone(lex(text).error)


class Controls(unittest.TestCase):
    def test_a_control_character_outside_is_an_error(self):
        for char in (
            "\x00",
            "\x01",
            "\x08",
            "\x0b",
            "\x1a",
            "\x1f",
            "\x7f",
            "\x80",
            "\x9f",
        ):
            with self.subTest(char=hex(ord(char))):
                result = lex("a " + char)
                self.assertEqual(
                    (result.error, result.error_at), ("control", 2)
                )

    def test_white_space_is_not_a_control_error(self):
        self.assertEqual(
            kinds("a\tb\x0cc\rd\ne\r\nf"),
            [("ident", letter) for letter in "abcdef"],
        )

    def test_a_control_from_an_escape_is_an_error(self):
        self.assertEqual(lex("a \\u0000").error, "control")


class Escapes(unittest.TestCase):
    def test_a_malformed_escape(self):
        result = lex("a \\u12")
        self.assertEqual((result.error, result.error_at), ("escape", 2))
        self.assertEqual([token.text for token in result.tokens], ["a"])

    def test_a_malformed_escape_inside_a_string_is_an_escape_error(self):
        self.assertEqual(lex('"\\u00zz"').error, "escape")
        self.assertEqual(lex("/* \\uxyz */").error, "escape")

    def test_a_malformed_escape_after_a_clean_prefix(self):
        self.assertEqual(lex("int x; \\u").error, "escape")

    def test_positions_are_raw(self):
        result = lex("a \\u0062 c")
        token = result.tokens[1]
        self.assertEqual((token.text, token.start, token.end), ("b", 2, 8))
        self.assertEqual(result.tokens[2].start, 9)

    def test_an_escaped_keyword_and_name(self):
        self.assertEqual(lex_one("\\u0069nt").kind, "keyword")
        self.assertEqual(lex_one("\\u0061b").text, "ab")

    def test_an_escaped_space_is_white_space(self):
        self.assertEqual(len(lex("a\\u0020b").tokens), 2)

    def test_an_escape_can_end_a_comment(self):
        result = lex("/* a *\\u002f b")
        self.assertEqual(result.comments[0].text, "/* a *\\u002f")
        self.assertEqual(result.tokens[0].text, "b")

    def test_an_escaped_line_end_ends_a_line_comment(self):
        result = lex("// a\\u000a b")
        self.assertEqual(result.comments[0].end, 4)
        self.assertEqual(result.tokens[0].text, "b")

    def test_an_escaped_quote_ends_a_string(self):
        self.assertEqual(lex_one('"a\\u0022').kind, "string")

    def test_an_escaped_backslash_starts_a_string_escape(self):
        self.assertEqual(lex_one('"\\u005cn"').kind, "string")


class Results(unittest.TestCase):
    def test_empty_text(self):
        result = lex("")
        self.assertEqual(
            (result.tokens, result.comments, result.error, result.error_at),
            ((), (), None, None),
        )

    def test_only_white_space(self):
        self.assertEqual(lex(" \n\t").tokens, ())

    def test_tokens_before_an_error_are_kept(self):
        result = lex("a b #")
        self.assertEqual([token.text for token in result.tokens], ["a", "b"])
        self.assertEqual(result.error_at, 4)

    def test_an_error_is_a_state_for_every_kind(self):
        for text in ("#", "1" * 65, "\x00", "\\u"):
            self.assertIn(lex(text).error, KINDS)

    def test_token_kinds_are_named(self):
        text = "a if 1 1.5 'c' \"s\" \"\"\"\n\"\"\" + ( "
        for token in lex(text).tokens:
            self.assertIn(token.kind, TOKEN_KINDS)

    def test_a_class(self):
        text = (
            "package p;\npublic final class A { int f(int a) { return "
            "a >> 1; } }\n"
        )
        result = lex(text)
        self.assertIsNone(result.error)
        self.assertEqual(result.tokens[0].text, "package")
        self.assertEqual(result.tokens[-1].text, "}")


class Random(unittest.TestCase):
    PIECES = (
        "a",
        "Z9",
        "$",
        "_",
        "0x",
        "1.",
        "e+",
        "'",
        '"',
        '"""',
        "\n",
        "\r",
        " ",
        "\t",
        "/*",
        "*/",
        "//",
        "\\",
        "\\u",
        "\\u00",
        "u",
        ">",
        ">>",
        "<",
        "(",
        ")",
        ".",
        "...",
        "1_",
        "L",
        "\x00",
        "\x85",
        "\u00e9",
        "\U0001f600",
        "0b",
        "p",
        "-",
        "=",
        "#",
    )

    def test_random_text_gives_a_result_or_a_named_error(self):
        rng = random.Random(20261223)
        for _ in range(3000):
            text = "".join(
                rng.choice(self.PIECES) for _ in range(rng.randint(0, 14))
            )
            result = lex(text)
            self.assertTrue(
                result.error is None or result.error in KINDS, text
            )
            self.assertEqual(
                result.error is None, result.error_at is None, text
            )
            for token in result.tokens:
                self.assertLess(token.start, token.end)
                self.assertIn(token.kind, TOKEN_KINDS)

    def test_random_bytes_of_ascii(self):
        rng = random.Random(7)
        for _ in range(500):
            text = "".join(
                chr(rng.randint(0, 255)) for _ in range(rng.randint(0, 40))
            )
            self.assertTrue(lex(text).error in (None, *KINDS))
