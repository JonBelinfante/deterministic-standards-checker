# python-kind: test
"""The lexer: every token class, every error and the limit of 64."""

import random
import unittest

from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import KEYWORDS, TOKEN_KINDS


def kinds(text):
    """Give the kinds.

    Args:
        text: The text.

    Returns:
        The result.
    """
    return [(token.kind, token.text) for token in lex(text).tokens]


def _one(text):
    """Give the one.

    Args:
        text: The text.

    Returns:
        The result.
    """
    result = lex(text)
    assert result.error is None, (text, result.error)
    assert len(result.tokens) == 1, (text, result.tokens)
    return result.tokens[0]


class Names(unittest.TestCase):
    def test_identifier_starts(self):
        for name in (
            "a",
            "Z",
            "$",
            "_x",
            "$a1",
            "caf\u00e9",
            "\u00a0",
            "\u4e2d",
        ):
            with self.subTest(name=name):
                self.assertEqual(_one(name).kind, "ident")

    def test_a_digit_cannot_start_a_name(self):
        self.assertEqual(kinds("a1 b"), [("ident", "a1"), ("ident", "b")])

    def test_every_keyword(self):
        for word in sorted(KEYWORDS):
            with self.subTest(word=word):
                self.assertEqual(_one(word).kind, "keyword")

    def test_contextual_words_are_names(self):
        for word in ("var", "record", "sealed", "permits", "yield", "when"):
            self.assertEqual(_one(word).kind, "ident")

    def test_a_keyword_prefix_is_a_name(self):
        self.assertEqual(_one("classy").kind, "ident")

    def test_non_sealed_is_three_tokens(self):
        self.assertEqual(
            kinds("non-sealed"),
            [("ident", "non"), ("op", "-"), ("ident", "sealed")],
        )

    def test_c1_is_not_part_of_a_name(self):
        for char in ("\x80", "\x85", "\x9f"):
            with self.subTest(char=hex(ord(char))):
                self.assertEqual(lex("a" + char + "b").error, "control")
                self.assertEqual(lex(char).error, "control")
                self.assertEqual(lex("ab").error, None)

    def test_u00a0_and_above_are_names(self):
        self.assertEqual(kinds("a\u00a0b"), [("ident", "a\u00a0b")])


class Numbers(unittest.TestCase):
    def test_integers(self):
        for text in (
            "0",
            "7",
            "42",
            "1_000",
            "1__0",
            "0L",
            "9l",
            "017",
            "0_7",
            "0x1F",
            "0Xff",
            "0xFFFF_FFFFL",
            "0b101",
            "0B1_0l",
            "00",
            "2147483648",
        ):
            with self.subTest(text=text):
                token = _one(text)
                self.assertEqual((token.kind, token.text), ("int", text))

    def test_floats(self):
        for text in (
            "1.",
            "1.5",
            ".5",
            "1e3",
            "1E+3",
            "1.5e-3",
            "1f",
            "1F",
            "1d",
            "1D",
            "1.f",
            ".5f",
            "09.5",
            "09e1",
            "09f",
            "1_0.0_1",
            "0e0",
            "0x1p3",
            "0x1.8p3",
            "0x.8p0",
            "0X1P-2f",
            "0x1.p1d",
            "0x1_0p1",
        ):
            with self.subTest(text=text):
                token = _one(text)
                self.assertEqual((token.kind, token.text), ("float", text))

    def test_a_dot_after_a_name_is_a_separator(self):
        self.assertEqual(
            kinds("a.b"), [("ident", "a"), ("sep", "."), ("ident", "b")]
        )

    def test_a_number_then_a_dot_member(self):
        self.assertEqual(kinds("1 .5"), [("int", "1"), ("float", ".5")])

    def test_malformed_numbers(self):
        for text in (
            "1_",
            "_1".replace("_1", "1_.0"),
            "1._5",
            "1.5_",
            "1e",
            "1e+",
            "1e_1",
            "1e1_",
            "0x",
            "0X_1",
            "0x1_",
            "0x1.8",
            "0x.p1",
            "0x1p",
            "0x1p+",
            "0b",
            "0b2",
            "0b1_",
            "0b12",
            "08",
            "09",
            "019",
            "1abc",
            "1$",
            "1__",
            "0x1g",
            "1\u00e9",
            "0xp1",
            "0x1.8_p1",
            "0x1.0_",
        ):
            with self.subTest(text=text):
                self.assertEqual(lex(text).error, "lexical")

    def test_a_literal_of_64_characters_is_read(self):
        token = _one("1" * 64)
        self.assertEqual(len(token.text), 64)
        self.assertEqual(_one("0x" + "f" * 62).kind, "int")
        self.assertEqual(_one("1." + "0" * 61 + "f").kind, "float")

    def test_a_literal_of_65_characters_is_a_limit(self):
        result = lex("1" * 65)
        self.assertEqual((result.error, result.error_at), ("literal", 0))
        self.assertEqual(lex("x = 0x" + "f" * 63).error, "literal")
        self.assertEqual(lex("1." + "0" * 62 + "f").error, "literal")

    def test_a_long_string_is_not_limited(self):
        self.assertEqual(_one('"' + "a" * 200 + '"').kind, "string")

    def test_a_malformed_literal_is_not_a_limit(self):
        self.assertEqual(lex("1" * 70 + "z").error, "lexical")


class Characters(unittest.TestCase):
    def test_characters(self):
        for text in (
            "'a'",
            "' '",
            "'\"'",
            "'\\n'",
            "'\\''",
            "'\\\\'",
            "'\\0'",
            "'\\377'",
            "'\\12'",
            "'\\s'",
            "'\\b'",
            "'\\t'",
            "'\\f'",
            "'\\r'",
            "'\\\"'",
            "'\u00e9'",
            "'\\u0041'",
        ):
            with self.subTest(text=text):
                self.assertEqual(_one(text).kind, "char")

    def test_malformed_characters(self):
        for text in (
            "''",
            "'a",
            "'ab'",
            "'\\q'",
            "'\\",
            "'\n'",
            "'\r'",
            "'",
            "'\\400'",
            "'\\1234'",
            "'\U0001f600'",
            "'\\u0041\\u0042'",
            "'\\ud83d\\ude00'",
            "'\\\n'",
        ):
            with self.subTest(text=text):
                self.assertIn(lex(text).error, ("lexical",))

    def test_octal_escape_lengths(self):
        self.assertEqual(_one("'\\7'").kind, "char")
        self.assertEqual(_one('"\\377x"').kind, "string")
        self.assertEqual(_one('"\\477"').kind, "string")
        self.assertEqual(len(lex('"\\3777"').tokens), 1)


class Strings(unittest.TestCase):
    def test_strings(self):
        for text in (
            '""',
            '"a"',
            '"a b"',
            '"\\s"',
            '"\\n\\t\\"\\\\"',
            '"\\0"',
            '"\\u0041"',
            '"\\123"',
            '"\'"',
            '"\\\'"',
            '"\u00e9\U0001f600"',
        ):
            with self.subTest(text=text):
                self.assertEqual(_one(text).kind, "string")

    def test_malformed_strings(self):
        for text in ('"', '"a', '"a\nb"', '"a\rb"', '"\\q"', '"\\', '"\\\n"'):
            with self.subTest(text=text):
                self.assertEqual(lex(text).error, "lexical")

    def test_text_blocks(self):
        for text in (
            '"""\n"""',
            '"""\r\n  a\r\n  """',
            '"""  \t\x0c\n x\n"""',
            '"""\n"a""b"""',
            '"""\n\\"""\n"""',
            '"""\n\\\n"""',
            '"""\n\\\r\n"""',
            '"""\n\\\r"""',
            '"""\n\\s\\n\\0"""',
            '"""\r"""',
            '"""\n""\\""""',
        ):
            with self.subTest(text=text):
                token = _one(text)
                self.assertEqual(token.kind, "textblock")
                self.assertEqual(token.text, text)

    def test_the_text_block_ends_at_the_first_three_quotes(self):
        self.assertEqual(
            kinds('"""\nx""" "y"'),
            [("textblock", '"""\nx"""'), ("string", '"y"')],
        )

    def test_malformed_text_blocks(self):
        for text in (
            '"""',
            '"""abc\n"""',
            '"""\n',
            '"""\nabc',
            '"""\n\\q"""',
            '"""\n\\',
            '"""   ',
            '"""\n"',
            '"""\n""',
        ):
            with self.subTest(text=text):
                self.assertEqual(lex(text).error, "lexical")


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
                token = _one(text)
                self.assertEqual((token.kind, token.text), ("sep", text))

    def test_operators(self):
        for text in (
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
        ):
            with self.subTest(text=text):
                token = _one(text)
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
        self.assertTrue(lex("> ").tokens[0].adjacent is False)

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
        self.assertEqual(_one("\\u0069nt").kind, "keyword")
        self.assertEqual(_one("\\u0061b").text, "ab")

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
        self.assertEqual(_one('"a\\u0022').kind, "string")

    def test_an_escaped_backslash_starts_a_string_escape(self):
        self.assertEqual(_one('"\\u005cn"').kind, "string")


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
        text = 'a if 1 1.5 \'c\' "s" """\n""" + ( '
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
