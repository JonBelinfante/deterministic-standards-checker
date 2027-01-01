# python-kind: test
"""Seeded random input gives a result and never an exception.

Four kinds of input, each of CASES cases from a fixed seed: random
bytes, random sequences of tokens, fixtures and comfort files with one
token deleted, doubled or swapped, and fixtures with bytes changed.
Every result must hold together: a tree only for a file that parsed, the
named error otherwise.
"""

from pathlib import Path
import random
import unittest

from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex
from javacheck.syntax.parse import Parsed, parse
from tests.test_syntax_fixtures import FIXTURES

CASES = 10_000
SHARDS = 4
COMFORT = sorted(
    (Path(__file__).parent.parent / "testdata" / "comfort").rglob("*.java")
)
STATES = ("parsed", "newer", "not-parsed", "not-utf8")
PIECES = (
    "class",
    "A",
    "{",
    "}",
    "(",
    ")",
    ";",
    "int",
    "x",
    "=",
    "1",
    "enum",
    "record",
    "interface",
    "@",
    "sealed",
    "non",
    "-",
    "permits",
    "extends",
    "implements",
    "public",
    "static",
    ",",
    "<",
    ">",
    ">>",
    ">>>",
    "void",
    "this",
    "super",
    "default",
    "...",
    "[",
    "]",
    "import",
    "package",
    ".",
    "*",
    "throws",
    "new",
    "_",
    "module",
    "open",
    "case",
    "instanceof",
    "switch",
    "->",
    "::",
    '"',
    "'",
    "/*",
    "*/",
    "//",
    "\\u",
    "\\u0041",
    "\n",
    "\r",
    "\r\n",
    " ",
    "\t",
    "\x0c",
    "\x85",
    "\u202e",
    '"""',
    "var",
    "yield",
    "when",
    "a_b",
    "0x",
    "1_",
    "1.5e3",
    "0b1",
    "'a'",
    '"s"',
    "if",
    "else",
    "for",
    "while",
    "do",
    "try",
    "catch",
    "finally",
    "return",
    "break",
    "continue",
    "throw",
    "final",
    "?",
    ":",
    "&&",
    "||",
    "!",
    "~",
    "+",
    "++",
    "--",
    "+=",
    ">>=",
    "\\{",
    'STR."\\{x}"',
    "int[]",
    "List<String>",
    "f()",
)


def _hold_together(test, data, result):
    # Assert every property that any result of `parse` must have: `test`
    # is the test case that reports, `data` the bytes that were parsed.
    test.assertIsInstance(result, Parsed)
    test.assertIn(result.state, STATES)
    test.assertEqual(result.error is None, result.state == "parsed", data)
    if result.error is not None:
        test.assertIn(result.error.kind, KINDS)
    test.assertEqual(result.unit is not None, result.state == "parsed")
    test.assertEqual(result.newer_at is not None, result.state == "newer")
    test.assertEqual(result.state == "not-utf8", not result.decoded.valid)
    if result.state != "parsed":
        test.assertEqual((result.tokens, result.comments), ((), ()))
        return
    unit = result.unit
    test.assertLessEqual(unit.last, len(result.tokens) - 1)
    ends = [token.end for token in result.tokens]
    test.assertEqual(ends, sorted(ends))


def mutate(text, generator):
    """Delete, double or swap a token, or give the text back.

    Args:
        text: The Java text.
        generator: The random generator that picks the token and edit.

    Returns:
        The changed text, or the text itself when it does not lex or has
        fewer than two tokens.
    """
    lexed = lex(text)
    tokens = lexed.tokens
    if lexed.error is not None or len(tokens) < 2:
        return text
    index = generator.randrange(len(tokens) - 1)
    token, after = tokens[index], tokens[index + 1]
    operation = generator.randrange(3)
    if operation == 0:
        return text[: token.start] + text[token.end :]
    if operation == 1:
        return text[: token.end] + " " + text[token.start :]
    return (
        text[: token.start]
        + text[after.start : after.end]
        + text[token.end : after.start]
        + text[token.start : token.end]
        + text[after.end :]
    )


def mutate_up_to(text, generator, most):
    """Mutate the text once, twice or up to this many times.

    Args:
        text: The text to change.
        generator: The random generator that picks each change.
        most: The most changes to make; at least one is made.

    Returns:
        The changed text.
    """
    for _ in range(generator.randint(1, most)):
        text = mutate(text, generator)
    return text


def change_up_to(data, generator, most):
    """Overwrite one to this many bytes of the data with random bytes.

    Args:
        data: The bytearray to change, which must not be empty.
        generator: The random generator that picks each place and byte.
        most: The most bytes to overwrite; at least one is.

    Returns:
        The same bytearray, changed.
    """
    for _ in range(generator.randint(1, most)):
        data[generator.randrange(len(data))] = generator.randrange(256)
    return data


SOURCES = tuple(FIXTURES.values()) + tuple(
    path.read_text(encoding="utf-8") for path in COMFORT
)


class Random(unittest.TestCase):
    """The quick random tests; the slow ones have classes of their own.

    The coverage tool shares work by test class.
    """

    def test_the_comfort_files_are_found(self):
        self.assertGreaterEqual(len(COMFORT), 6)
        for path in COMFORT:
            self.assertEqual(
                parse(path.read_bytes()).state, "parsed", path.name
            )






    def test_the_same_bytes_give_the_same_result(self):
        generator = random.Random(17)
        for _ in range(500):
            text = mutate(generator.choice(SOURCES), generator)
            first, second = parse(text.encode("utf-8")), parse(
                text.encode("utf-8")
            )
            self.assertEqual(
                (first.state, first.error, first.newer_at),
                (second.state, second.error, second.newer_at),
            )
            self.assertEqual(first.unit, second.unit)
            self.assertEqual(first.tokens, second.tokens)

    def test_a_file_cut_short_at_every_token(self):
        for name, text in FIXTURES.items():
            lexed = lex(text)
            for token in lexed.tokens:
                data = text[: token.end].encode("utf-8")
                with self.subTest(name=name, cut=token.end):
                    _hold_together(self, data, parse(data))


class RandomBytes(unittest.TestCase):
    """Random bytes, in a class of their own to share the work."""

    def test_random_bytes(self):
        generator = random.Random(20261223)
        for _ in range(CASES):
            data = bytes(
                generator.randrange(256)
                for _ in range(generator.randint(0, 80))
            )
            _hold_together(self, data, parse(data))


class RandomBytesOfJava(unittest.TestCase):
    """Random bytes of Java's alphabet, in a class of their own."""

    def test_random_bytes_from_the_alphabet_of_java(self):
        generator = random.Random(31)
        alphabet = b"abcxyz019 \t\r\n{}()[]<>;,.=+-*/&|!?:@\"'\\_$#%^~"
        for _ in range(CASES):
            data = bytes(
                generator.choice(alphabet)
                for _ in range(generator.randint(0, 80))
            )
            _hold_together(self, data, parse(data))


class RandomTokens(unittest.TestCase):
    """Random tokens, in a class of their own."""

    def test_random_sequences_of_tokens(self):
        generator = random.Random(7)
        for _ in range(CASES):
            count = generator.randint(0, 40)
            text = "".join(
                generator.choice(PIECES) + generator.choice((" ", "", "\n"))
                for _ in range(count)
            )
            data = text.encode("utf-8")
            _hold_together(self, data, parse(data))


def _changed_tokens(test, seed):
    # A quarter of the cases of the changed-token test, from one seed.
    generator = random.Random(seed)
    refused = 0
    for _ in range(CASES // SHARDS):
        text = mutate_up_to(generator.choice(SOURCES), generator, 3)
        data = text.encode("utf-8")
        result = parse(data)
        _hold_together(test, data, result)
        refused += result.state != "parsed"
    test.assertGreater(refused, CASES // SHARDS // 10)


class ChangedTokens(unittest.TestCase):
    """Changed tokens, a quarter of the cases, in a class of its own."""

    def test_a_token_deleted_doubled_or_swapped(self):
        _changed_tokens(self, 11)


class ChangedTokensSecond(unittest.TestCase):
    """Changed tokens, the second quarter of the cases."""

    def test_a_token_deleted_doubled_or_swapped(self):
        _changed_tokens(self, 1011)


class ChangedTokensThird(unittest.TestCase):
    """Changed tokens, the third quarter of the cases."""

    def test_a_token_deleted_doubled_or_swapped(self):
        _changed_tokens(self, 2011)


class ChangedTokensFourth(unittest.TestCase):
    """Changed tokens, the last quarter of the cases."""

    def test_a_token_deleted_doubled_or_swapped(self):
        _changed_tokens(self, 3011)


class ChangedBytes(unittest.TestCase):
    """Changed bytes, in a class of their own."""

    def test_bytes_changed_in_a_file(self):
        generator = random.Random(13)
        sources = [text.encode("utf-8") for text in SOURCES if text]
        for _ in range(CASES):
            data = bytearray(generator.choice(sources))
            change_up_to(data, generator, 4)
            _hold_together(self, bytes(data), parse(bytes(data)))
