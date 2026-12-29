# python-kind: test
"""The one entry point: the four states of a file, no exception."""

import random
import unittest

from javacheck.syntax import errors
from javacheck.syntax.parse import Parsed, parse
from javacheck.syntax.tree_decls import CompilationUnit
from tests.test_syntax_random import change_up_to


OK = (
    b"// java-kind: library\npackage a.b;\n\nimport java.util.List;\n\npublic "
    b"final class A {\n}\n"
)


def failed(text, kind, state="not-parsed"):
    """Say whether a text parses to a given state and error kind.

    Args:
        text: The Java text, as text or as bytes.
        kind: The kind of error expected, or None for no error.
        state: The state expected.

    Returns:
        True when the parse gave that state and that error kind.
    """
    result = parse(text if isinstance(text, bytes) else text.encode("utf-8"))
    return (result.state, result.error.kind if result.error else None) == (
        state,
        kind,
    )


def parentheses(depth):
    """A class whose field is a number in this many parentheses.

    Args:
        depth: The number of parentheses around the number.

    Returns:
        The Java text.
    """
    return "class A { int x = " + "(" * depth + "1" + ")" * depth + "; }"


class Parsed4(unittest.TestCase):
    def test_a_file_that_parses(self):
        result = parse(OK)
        self.assertEqual(result.state, "parsed")
        self.assertEqual(result.profile, "library")
        self.assertIsNone(result.error)
        self.assertIsNone(result.newer_at)
        self.assertIsInstance(result.unit, CompilationUnit)
        self.assertEqual(result.decoded.text, OK.decode("utf-8"))
        self.assertTrue(result.tokens)
        self.assertEqual(
            [comment.text for comment in result.comments],
            ["// java-kind: library"],
        )

    def test_the_comments_are_in_the_tree(self):
        self.assertEqual(len(parse(OK).unit.comments), 1)

    def test_every_kind_and_no_kind(self):
        for kind in ("application", "library", "test", None):
            text = (
                f"// java-kind: {kind}\nclass A {{ }}\n"
                if kind
                else "class A { }\n"
            )
            with self.subTest(kind=kind):
                self.assertEqual(parse(text.encode()).profile, kind)

    def test_an_empty_file_is_an_empty_unit(self):
        result = parse(b"")
        self.assertEqual(result.state, "parsed")
        self.assertEqual(result.unit.types, ())
        self.assertIsNone(result.profile)

    def test_a_byte_order_mark_is_not_part_of_the_text_or_the_kind(self):
        result = parse(b"\xef\xbb\xbf// java-kind: test\nclass A { }\n")
        self.assertEqual((result.state, result.profile), ("parsed", "test"))
        self.assertTrue(result.decoded.bom)

    def test_line_ends_of_every_kind(self):
        for end in ("\r\n", "\r", "\n"):
            with self.subTest(end=repr(end)):
                result = parse(
                    f"// java-kind: test{end}class A {{{end}}}{end}".encode()
                )
                self.assertEqual(
                    (result.state, result.profile), ("parsed", "test")
                )


class NotUtf8(unittest.TestCase):
    def test_bytes_that_are_not_text(self):
        for data in (
            b"\xff",
            b"class A { } \xc3",
            b"// java-kind: test\n\xe9\n",
            b"\x80\x81",
        ):
            with self.subTest(data=data):
                result = parse(data)
                self.assertEqual(result.state, "not-utf8")
                self.assertEqual(result.error.kind, "encoding")
                self.assertEqual(result.decoded.text, "")
                self.assertFalse(result.decoded.valid)
                self.assertIsNone(result.profile)
                self.assertEqual(
                    (result.tokens, result.comments, result.unit),
                    ((), (), None),
                )


class NotParsed(unittest.TestCase):
    def test_each_lexical_error(self):
        self.assertTrue(failed("class A { int x = #; }", "lexical"))
        self.assertTrue(failed("class A { /* }", "lexical"))
        self.assertTrue(failed('class A { String s = "a; }', "lexical"))
        self.assertTrue(failed("class A { int x = 0x; }", "lexical"))
        self.assertTrue(failed("class A { int \\u00zz; }", "escape"))
        self.assertTrue(
            failed("class A { int x = " + "1" * 65 + "; }", "literal")
        )

    def test_a_control_character_outside_a_comment_or_literal(self):
        for char in (
            "\x00",
            "\x01",
            "\x7f",
            "\x80",
            "\x85",
            "\x9f",
            "\u202a",
            "\u202e",
            "\u2066",
            "\u2069",
        ):
            with self.subTest(char=repr(char)):
                self.assertTrue(
                    failed(f"class A {{ int a{char}b; }}", "control")
                )
                self.assertTrue(failed(f"class A {{ {char} }}", "control"))
                self.assertTrue(failed(f"{char}class A {{ }}", "control"))

    def test_a_control_character_in_a_comment_or_literal_is_read(self):
        for char in ("\x01", "\x85", "\u202e"):
            with self.subTest(char=repr(char)):
                text = (
                    "class A "
                    f'{{ String s = "{char}"; /* {char} */ // {char}\n}}'
                )
                self.assertEqual(parse(text.encode()).state, "parsed")

    def test_the_characters_next_to_the_bidirectional_ones_are_names(self):
        for char in (
            "\u2029",
            "\u202f",
            "\u2065",
            "\u206a",
            "\u00a0",
            "\u00e9",
        ):
            with self.subTest(char=repr(char)):
                self.assertEqual(
                    parse(f"class A {{ int a{char}b; }}".encode()).state,
                    "parsed",
                )

    def test_a_form_feed_is_white_space(self):
        result = parse(b"class A {\x0c int x;\x0c}\x0c\n")
        self.assertEqual(result.state, "parsed")
        self.assertEqual(
            [token.text for token in result.tokens][:3], ["class", "A", "{"]
        )

    def test_a_syntax_error(self):
        for text in (
            "class",
            "class A {",
            "class A { int }",
            "int x = ;",
            "class A { void f() { 1 + ; } }",
            "package p",
            "}",
            "class A { } class",
        ):
            with self.subTest(text=text):
                self.assertTrue(failed(text, "syntax"))

    def test_nesting_of_sixty_four_levels_is_read_and_one_more_is_refused(
        self,
    ):
        self.assertEqual(parse(parentheses(63).encode()).state, "parsed")
        self.assertTrue(failed(parentheses(64), "nesting"))
        self.assertTrue(failed(parentheses(65), "nesting"))

    def test_a_module_declaration(self):
        for text in (
            "module a.b { }",
            "open module a { requires b; }",
            "import a.B;\n@A module m { }",
        ):
            with self.subTest(text=text):
                self.assertTrue(failed(text, "module"))

    def test_the_kind_is_kept_when_the_file_does_not_parse(self):
        for text in (
            "class A {",
            "int x = #;",
            "module m { }",
            "void main() { }",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    parse(
                        f"// java-kind: application\n{text}".encode()
                    ).profile,
                    "application",
                )

    def test_an_error_gives_no_tree_and_no_tokens(self):
        result = parse(b"class A {")
        self.assertEqual(
            (result.tokens, result.comments, result.unit), ((), (), None)
        )

    def test_the_error_names_only_its_kind(self):
        marker = "q9z7VALUE4411"
        result = parse(f'class A {{ int {marker} = "{marker}" }}'.encode())
        self.assertEqual(result.error.kind, "syntax")
        self.assertNotIn(marker, errors.describe(result.error))
        self.assertNotIn(marker, repr(result.error))


class Newer(unittest.TestCase):
    def test_the_state_and_the_offset(self):
        result = parse(b"class A { void f() { int _ = 1; } }")
        self.assertEqual(
            (result.state, result.error.kind, result.newer_at),
            ("newer", "newer", 25),
        )
        self.assertEqual((result.tokens, result.unit), ((), None))

    def test_the_kind_is_kept(self):
        self.assertEqual(
            parse(b"// java-kind: test\nvoid main() { }").profile, "test"
        )


class ThePoll(unittest.TestCase):
    def test_it_is_called_as_parsing(self):
        seen = []
        parse(
            ("class A { int x = 1" + " + 1" * 400 + "; }").encode(),
            seen.append,
        )
        self.assertTrue(seen)
        self.assertEqual(set(seen), {"parsing"})

    def test_what_it_raises_is_not_caught(self):
        class StopError(Exception):
            pass

        def poll(where):
            raise StopError

        with self.assertRaises(StopError):
            parse(
                ("class A { int x = 1" + " + 1" * 400 + "; }").encode(), poll
            )


class NeverRaises(unittest.TestCase):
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
        "//",
        "\\u",
        "\n",
        "\r",
        " ",
        "\x85",
        "\x0c",
        "\u202e",
        '"""',
        "var",
        "yield",
        "a_b",
        "0x",
        "1_",
        'STR."\\{x}"',
    )

    def test_seeded_random_text_gives_a_state_or_a_named_error(self):
        generator = random.Random(20261223)
        for _ in range(3000):
            text = "".join(
                generator.choice(self.PIECES)
                + generator.choice((" ", "", "\n"))
                for _ in range(generator.randint(0, 40))
            )
            result = parse(text.encode("utf-8"))
            self.assertIsInstance(result, Parsed)
            self.assertIn(result.state, ("parsed", "newer", "not-parsed"))
            self.assertEqual(result.error is None, result.state == "parsed")
            self.assertIn(
                result.error.kind if result.error else None,
                (None, *errors.KINDS),
            )
            self.assertEqual(result.unit is not None, result.state == "parsed")

    def test_seeded_random_bytes(self):
        generator = random.Random(7)
        for _ in range(1500):
            data = bytes(
                generator.randrange(256)
                for _ in range(generator.randint(0, 60))
            )
            result = parse(data)
            self.assertIn(
                result.state, ("parsed", "newer", "not-parsed", "not-utf8")
            )
            self.assertEqual(
                result.state == "not-utf8", not result.decoded.valid
            )

    def test_mutated_files(self):
        generator = random.Random(11)
        base = (
            OK
            + b"class B { void f(int a) { switch (a) { default -> { } } } }\n"
        )
        for _ in range(1500):
            data = bytearray(base)
            change_up_to(data, generator, 4)
            result = parse(bytes(data))
            self.assertIn(
                result.state, ("parsed", "newer", "not-parsed", "not-utf8")
            )

    def test_every_prefix_of_a_file(self):
        text = (
            OK
            + b"class B<T extends Number> "
            + b"{ T f(T a) { return a == null ? a : (T) a; } }\n"
        )
        for size, _ in enumerate(text):
            self.assertIn(
                parse(text[:size]).state,
                ("parsed", "newer", "not-parsed", "not-utf8"),
            )

    def test_the_states_hold_for_each_error_of_the_lexer(self):
        for kind in ("lexical", "escape", "control", "literal"):
            self.assertIn(kind, errors.KINDS)
