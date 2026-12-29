# python-kind: test
"""The tokens, comments and white space give back the text."""

import random
import unittest

from javacheck.syntax.escapes import translate
from javacheck.syntax.lexer import lex

FIXTURES = (
    "",
    "\n",
    "// java-kind: class\npackage a.b;\n\nimport java.util.*;\n",
    "/** Doc.\n * More. */\npublic final class A<T extends List<List<X>>> {\n"
    "    private static final long N = 0xFFFF_FFFFL + 1_000 + 0b1010 + 017;\n"
    "    double d = 1.5e-3 + .5f + 0x1.8p3 + 1e10;\n"
    "    char c = '\\n', q = '\\'';\n"
    '    String s = "a\\sb\\t\\"c";\n'
    '    String t = """\n        text "" block \\\n        end\\s\n        """'
    ";\n"
    "    void m(int a, int... rest) {\n"
    "        a >>>= 1; a >>= 2; a = a >> 1; a = a >>> 1; boolean b = a >= 1;\n"
    "        Runnable r = () -> {}; Object o = A::m; // tail\n"
    "        /* inline */ a++; --a;\n"
    "    }\n"
    "}\n",
    "class A {\r\n  int x; // crlf\r\n}\r\n",
    "class A {\r  int x;\r}\r",
    'class A { int caf\u00e9 = 1; String s = "\U0001f600"; }\n\t\x0c \n',
    "class \\u0041 { /* \\u002a/ int x; }\n",
    "// last line without a newline",
    "@interface A { int v() default 1; }\n",
    "int a = b<c>d;",
)


def _rebuild(raw):
    """Join tokens, comments and the white space between them.

    Args:
        raw: The raw.

    Returns:
        The result.
    """
    result = lex(raw)
    assert result.error is None, result.error
    pieces = [(token.start, token.end) for token in result.tokens]
    pieces += [(comment.start, comment.end) for comment in result.comments]
    out = []
    position = 0
    for start, end in sorted(pieces):
        gap = raw[position:start]
        assert not translate(gap).text.strip(" \t\x0c\r\n"), repr(gap)
        out += [gap, raw[start:end]]
        position = end
    out.append(raw[position:])
    assert not translate(raw[position:]).text.strip(" \t\x0c\r\n")
    return "".join(out), result


class Lossless(unittest.TestCase):
    def test_every_fixture_is_rebuilt(self):
        for raw in FIXTURES:
            with self.subTest(raw=raw[:30]):
                self.assertEqual(_rebuild(raw)[0], raw)

    def test_pieces_are_in_order_and_do_not_overlap(self):
        for raw in FIXTURES:
            with self.subTest(raw=raw[:30]):
                result = lex(raw)
                pieces = sorted(
                    [(token.start, token.end) for token in result.tokens]
                    + [
                        (comment.start, comment.end)
                        for comment in result.comments
                    ]
                )
                for (_, end), (start, _) in zip(
                    pieces, pieces[1:], strict=False
                ):
                    self.assertLessEqual(end, start)
                self.assertEqual(
                    [token.start for token in result.tokens],
                    sorted(token.start for token in result.tokens),
                )

    def test_a_comment_text_is_its_raw_slice(self):
        for raw in FIXTURES:
            for comment in lex(raw).comments:
                self.assertEqual(
                    comment.text, raw[comment.start : comment.end]
                )

    def test_a_token_without_escapes_is_its_raw_slice(self):
        for raw in FIXTURES:
            if "\\u" in raw:
                continue
            for token in lex(raw).tokens:
                self.assertEqual(token.text, raw[token.start : token.end])

    def test_random_valid_text_is_rebuilt(self):
        rng = random.Random(20261223)
        words = (
            "a",
            "b1",
            "int",
            "1",
            "0x1F",
            "1.5",
            "+",
            ">",
            ">>",
            "(",
            ")",
            "{",
            "}",
            ";",
            "'x'",
            '"s"',
            "/* c */",
            "// l\n",
            " ",
            "\n",
            "\t",
            "\r\n",
            "\\u0041",
            "...",
            "@",
        )
        for _ in range(1000):
            raw = "".join(rng.choice(words) for _ in range(rng.randint(0, 25)))
            result = lex(raw)
            if result.error is None:
                self.assertEqual(_rebuild(raw)[0], raw, raw)
