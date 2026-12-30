# python-kind: test
"""The lexer: names, numbers, characters and strings."""

import unittest

from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import KEYWORDS


def kinds(text):
    """Lex a text and list its tokens as kind and text.

    Args:
        text: The Java text to lex.

    Returns:
        A list of `(kind, text)` pairs, one for each token.
    """
    return [(token.kind, token.text) for token in lex(text).tokens]


def lex_one(text):
    """Lex a text that must make exactly one token and give the token.

    Args:
        text: The Java text to lex.

    Returns:
        The one token of the text.

    Raises:
        AssertionError: When the lexer gives an error, or any number of
            tokens but one.
    """
    result = lex(text)
    if result.error is not None or len(result.tokens) != 1:
        raise AssertionError((text, result.error, result.tokens))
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
                self.assertEqual(lex_one(name).kind, "ident")

    def test_a_digit_cannot_start_a_name(self):
        self.assertEqual(kinds("a1 b"), [("ident", "a1"), ("ident", "b")])

    def test_every_keyword(self):
        for word in sorted(KEYWORDS):
            with self.subTest(word=word):
                self.assertEqual(lex_one(word).kind, "keyword")

    def test_contextual_words_are_names(self):
        for word in ("var", "record", "sealed", "permits", "yield", "when"):
            self.assertEqual(lex_one(word).kind, "ident")

    def test_a_keyword_prefix_is_a_name(self):
        self.assertEqual(lex_one("classy").kind, "ident")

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
                token = lex_one(text)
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
                token = lex_one(text)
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
        token = lex_one("1" * 64)
        self.assertEqual(len(token.text), 64)
        self.assertEqual(lex_one("0x" + "f" * 62).kind, "int")
        self.assertEqual(lex_one("1." + "0" * 61 + "f").kind, "float")

    def test_a_literal_of_65_characters_is_a_limit(self):
        result = lex("1" * 65)
        self.assertEqual((result.error, result.error_at), ("literal", 0))
        self.assertEqual(lex("x = 0x" + "f" * 63).error, "literal")
        self.assertEqual(lex("1." + "0" * 62 + "f").error, "literal")

    def test_a_long_string_is_not_limited(self):
        self.assertEqual(lex_one('"' + "a" * 200 + '"').kind, "string")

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
                self.assertEqual(lex_one(text).kind, "char")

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
        self.assertEqual(lex_one("'\\7'").kind, "char")
        self.assertEqual(lex_one('"\\377x"').kind, "string")
        self.assertEqual(lex_one('"\\477"').kind, "string")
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
            "\"'\"",
            "\"\\'\"",
            '"\u00e9\U0001f600"',
        ):
            with self.subTest(text=text):
                self.assertEqual(lex_one(text).kind, "string")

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
                token = lex_one(text)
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
