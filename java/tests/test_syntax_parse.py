# python-kind: test
"""The one entry point: the four states of a file, no exception."""

import random
import sys
import unittest

from javacheck.syntax import errors
from javacheck.syntax.parse import Parsed, parse
from javacheck.syntax.tree import CompilationUnit

OK = (
    b"// java-kind: library\npackage a.b;\n\nimport java.util.List;\n\npublic "
    b"final class A {\n}\n"
)


def failed(text, kind, state="not-parsed"):
    """Give the failed.

    Args:
        text: The text.
        kind: The kind.
        state: The state.

    Returns:
        The result.
    """
    result = parse(text if isinstance(text, bytes) else text.encode("utf-8"))
    return (result.state, result.error.kind if result.error else None) == (
        state,
        kind,
    )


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
                self.assertEqual(
                    parse(
                        "class A "
                        f'{{ String s = "{char}"; /* {char} */ // {char}\n}}'.encode()
                    ).state,
                    "parsed",
                )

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
        def parens(depth):
            return (
                "class A { int x = " + "(" * depth + "1" + ")" * depth + "; }"
            )

        self.assertEqual(parse(parens(63).encode()).state, "parsed")
        self.assertTrue(failed(parens(64), "nesting"))
        self.assertTrue(failed(parens(65), "nesting"))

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


class TheLimitsAreHeldOnEveryPython(unittest.TestCase):
    LIMITS = {
        # name: (builder, the most levels of it that are read; one more
        # is refused as nesting) The class body takes one level, so a
        # construct inside it has 63 left.
        "parentheses": (
            lambda depth: "class A { int x = "
            + "(" * depth
            + "1"
            + ")" * depth
            + "; }",
            63,
        ),
        "blocks": (
            lambda depth: "class A { void f() { "
            + "{" * depth
            + "}" * depth
            + " } }",
            62,
        ),
        "calls": (
            lambda depth: "class A { int x = "
            + "f(" * depth
            + "1"
            + ")" * depth
            + "; }",
            63,
        ),
        "generic arguments": (
            lambda depth: "class A { "
            + "L<" * depth
            + "X"
            + ">" * depth
            + " x; }",
            63,
        ),
        "member classes": (
            lambda depth: "class A { "
            + "class B { " * depth
            + "}" * depth
            + " }",
            63,
        ),
        "local classes": (
            lambda depth: "class A { void f() { "
            + "class B { void f() { " * depth
            + "}  }" * depth
            + " } }",
            31,
        ),
        "lambdas": (
            lambda depth: "class A { Object o = " + "() -> " * depth + "1; }",
            63,
        ),
        "array initialisers": (
            lambda depth: "class A { Object o = "
            + "{" * depth
            + "}" * depth
            + "; }",
            63,
        ),
        "indexes": (
            lambda depth: "class A { int x = "
            + "a[" * depth
            + "1"
            + "]" * depth
            + "; }",
            63,
        ),
        "switch statements": (
            lambda depth: "class A { void f(int a) { "
            + "switch (a) { case 1: " * depth
            + ";"
            + "}" * depth
            + " } }",
            31,
        ),
        "switch expressions": (
            lambda depth: "class A { int f(int a) { return "
            + "switch (a) { default -> " * depth
            + "1"
            + "; }" * depth
            + "; } }",
            31,
        ),
        "conditionals": (
            lambda depth: "class A { int x = "
            + "a ? 1 : (" * depth
            + "1"
            + ")" * depth
            + "; }",
            31,
        ),
        "try": (
            lambda depth: "class A { void f() { "
            + "try {" * depth
            + "} finally { }" * depth
            + " } }",
            62,
        ),
        "anonymous classes in a method": (
            lambda depth: "class X { void f() { "
            + "new A() { void f() { " * depth
            + "}  }; " * depth
            + " } }",
            15,
        ),
        "anonymous classes in a field": (
            lambda depth: "class X { Object o = "
            + "new A() { Object o = " * depth
            + "null; "
            + "}; " * depth
            + "}",
            21,
        ),
    }

    @staticmethod
    def from_a_deep_caller(frames, text):
        if frames == 0:
            return parse(text.encode())
        return TheLimitsAreHeldOnEveryPython.from_a_deep_caller(
            frames - 1, text
        )

    def test_each_construct_is_read_at_the_limit_and_refused_one_over(self):
        # Java decision 008: 64 levels, with the caller 300 frames deep,
        # on every Python.
        for name, (build, most) in self.LIMITS.items():
            with self.subTest(construct=name, version=sys.version_info[:2]):
                self.assertEqual(
                    self.from_a_deep_caller(300, build(most)).state, "parsed"
                )
                over = self.from_a_deep_caller(300, build(most + 1))
                self.assertEqual(
                    (over.state, over.error.kind), ("not-parsed", "nesting")
                )

    def test_a_hundred_levels_of_anything_never_raise(self):
        for name, (build, _) in self.LIMITS.items():
            for depth in (1, 100, 101, 200):
                with self.subTest(construct=name, depth=depth):
                    result = self.from_a_deep_caller(300, build(depth))
                    self.assertIn(result.state, ("parsed", "not-parsed"))
                    if result.state == "not-parsed":
                        self.assertEqual(result.error.kind, "nesting")

    def test_a_switch_counts_as_two_levels(self):
        def switches(depth):
            return (
                "class A { void f(int a) { "
                + "switch (a) { case 1: " * depth
                + ";"
                + "}" * depth
                + " } }"
            )

        self.assertEqual(parse(switches(31).encode()).state, "parsed")
        self.assertTrue(failed(switches(32), "nesting"))

    def test_an_anonymous_body_counts_as_three_levels(self):
        def field(depth):
            return (
                "class X { Object o = "
                + "new A() { Object o = " * depth
                + "null; "
                + "}; " * depth
                + "}"
            )

        self.assertEqual(parse(field(21).encode()).state, "parsed")
        self.assertTrue(failed(field(22), "nesting"))

    def test_loops_have_no_limit(self):
        chain = "class A { int x = 1" + " + 1" * 5000 + "; }"
        self.assertEqual(parse(chain.encode()).state, "parsed")
        branches = (
            "class A { void f() { if (a) { } "
            + "else if (a) { } " * 5000
            + " } }"
        )
        self.assertEqual(parse(branches.encode()).state, "parsed")
        members = "class A { int x = a" + ".b()" * 5000 + "; }"
        self.assertEqual(parse(members.encode()).state, "parsed")

    def test_a_recursion_error_is_the_nesting_error(self):
        # The same file is read with little room left on the stack: the
        # answer is a state, not a raise.
        text = (
            "class A { int x = " + "f(" * 63 + "1" + ")" * 63 + "; }"
        ).encode()

        def used():
            count, frame = 0, sys._getframe()
            while frame is not None:
                count, frame = count + 1, frame.f_back
            return count

        def deep(count):
            if count == 0:
                return parse(text)
            return deep(count - 1)

        room = sys.getrecursionlimit() - used()
        result = deep(room - 20)
        self.assertEqual(
            (result.state, result.error.kind), ("not-parsed", "nesting")
        )
        self.assertEqual(deep(0).state, "parsed")

    def test_no_code_changes_the_recursion_limit(self):
        before = sys.getrecursionlimit()
        parse(b"class A { }")
        self.assertEqual(sys.getrecursionlimit(), before)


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
            for _ in range(generator.randint(1, 4)):
                data[generator.randrange(len(data))] = generator.randrange(256)
            result = parse(bytes(data))
            self.assertIn(
                result.state, ("parsed", "newer", "not-parsed", "not-utf8")
            )

    def test_every_prefix_of_a_file(self):
        text = (
            OK
            + b"class B<T extends Number> { T f(T a) { return a == null ? a : (T) a; } }\n"
        )
        for size in range(len(text)):
            self.assertIn(
                parse(text[:size]).state,
                ("parsed", "newer", "not-parsed", "not-utf8"),
            )

    def test_the_states_hold_for_each_error_of_the_lexer(self):
        for kind in ("lexical", "escape", "control", "literal"):
            self.assertIn(kind, errors.KINDS)
