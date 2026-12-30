# python-kind: test
"""The layout of a file does not change its tree.

The same file with blank lines, other white space, comments or other
line ends between the tokens gives the same tokens and the same tree,
and only the positions move. The comments are the one thing in the tree
that follows the text, so they are left out of the comparison.
"""

import dataclasses
import unittest

from javacheck.syntax.lexer import lex
from javacheck.syntax.parse import parse
from tests.test_syntax_fixtures import FIXTURES
from tests.test_syntax_lossless import FIXTURES as LOSSLESS

TEXTS = {
    **FIXTURES,
    **{f"lossless-{_}": text for _, text in enumerate(LOSSLESS)},
}
GAPS = {
    "blank lines": lambda _: "\n\n",
    "white space": lambda _: " \t \x0c  ",
    "comments": lambda _: "/* c */",
    "a line comment": lambda _: "// c\n",
    "a mix": lambda _: ("\n", " /* m */ ", "\t", "\n\n  // m\n")[_ % 4],
}


def plain(text):
    """The text with every line end as LF.

    Args:
        text: The Java text.

    Returns:
        The text with CR LF and a lone CR changed to LF.
    """
    return text.replace("\r\n", "\n").replace("\r", "\n")


def spread(text, gap):
    """Put something between tokens where that cannot change them.

    Args:
        text: The Java text.
        gap: A function from the index of a token to the white space or
            comment put after it.

    Returns:
        The text with the gaps put in, or the text itself when it does
        not lex or has fewer than two tokens.
    """
    lexed = lex(text)
    if lexed.error is not None or len(lexed.tokens) < 2:
        return text
    tokens = lexed.tokens
    pieces, position = [text[: tokens[0].start]], tokens[0].start
    for index, token in enumerate(tokens):
        pieces.append(text[position : token.end])
        position = token.end
        after = tokens[index + 1] if index + 1 < len(tokens) else None
        if after is not None and _may_split(tokens, index):
            pieces.append(gap(index))
    pieces.append(text[position:])
    return "".join(pieces)


def _may_split(tokens, index):
    # Not inside `>>`, `>>>` or `non-sealed`.
    here, after = tokens[index], tokens[index + 1]
    if here.adjacent:
        return False
    return not (
        {here.text, after.text} & {"non", "sealed"}
        and "-" in (here.text, after.text)
    )


def cased(text):
    """The same file with each of the three line ends.

    Args:
        text: The Java text.

    Returns:
        A dict from LF, CRLF and CR to the text with that line end.
    """
    return {
        "LF": plain(text),
        "CRLF": plain(text).replace("\n", "\r\n"),
        "CR": plain(text).replace("\n", "\r"),
    }


def facts(result):
    """What must not move: kinds, texts, adjacency and the tree.

    Args:
        result: What `parse` gave for a file.

    Returns:
        The tokens as kind, text and adjacency, and the unit without
        its comments.
    """
    tokens = [
        (
            token.kind,
            plain(token.text) if token.kind == "textblock" else token.text,
            token.adjacent,
        )
        for token in result.tokens
    ]
    unit = dataclasses.replace(result.unit, comments=())
    return tokens, unit


def _same_under_layout(case, name, changed, original):
    # Check that a change of layout leaves the tokens and tree alone;
    # `case` is the test case that reports a difference, and `name` says
    # what the text is.
    before, after = parse(original.encode("utf-8")), parse(
        changed.encode("utf-8")
    )
    case.assertEqual((before.state, after.state), ("parsed", "parsed"), name)
    case.assertEqual(facts(before)[0], facts(after)[0], name)
    case.assertEqual(facts(before)[1], facts(after)[1], name)
    case.assertEqual(before.profile, after.profile, name)


class Layout(unittest.TestCase):

    def test_the_fixtures_all_parse(self):
        for name, text in FIXTURES.items():
            with self.subTest(name=name):
                self.assertEqual(parse(text.encode("utf-8")).state, "parsed")

    def test_most_of_the_older_fixtures_parse_too(self):
        parsed = [
            name
            for name, text in TEXTS.items()
            if parse(text.encode("utf-8")).state == "parsed"
        ]
        self.assertGreaterEqual(len(parsed), len(TEXTS) - 1)

    def test_extra_material_between_tokens(self):
        for name, text in TEXTS.items():
            if parse(text.encode("utf-8")).state != "parsed":
                continue
            for what, gap in GAPS.items():
                with self.subTest(name=name, what=what):
                    _same_under_layout(self, name, spread(text, gap), text)

    def test_every_line_end(self):
        for name, text in TEXTS.items():
            if parse(text.encode("utf-8")).state != "parsed":
                continue
            for end, changed in cased(text).items():
                with self.subTest(name=name, end=end):
                    _same_under_layout(self, name, changed, plain(text))

    def test_layout_and_line_ends_together(self):
        for name, text in TEXTS.items():
            if parse(text.encode("utf-8")).state != "parsed":
                continue
            for end, changed in cased(
                spread(plain(text), GAPS["a mix"])
            ).items():
                with self.subTest(name=name, end=end):
                    _same_under_layout(self, name, changed, plain(text))

    def test_the_positions_do_move(self):
        text = FIXTURES["statements"]
        before, after = parse(text.encode("utf-8")), parse(
            spread(text, GAPS["blank lines"]).encode("utf-8")
        )
        self.assertGreater(after.tokens[-1].start, before.tokens[-1].start)
        self.assertEqual(len(before.tokens), len(after.tokens))
        self.assertNotEqual(before.decoded.text, after.decoded.text)

    def test_the_comparison_notices_a_real_change(self):
        text = FIXTURES["statements"]
        changed = text.replace("a = 1,", "a = 2,")
        before, after = parse(text.encode("utf-8")), parse(
            changed.encode("utf-8")
        )
        self.assertNotEqual(facts(before)[0], facts(after)[0])
        text = FIXTURES["generics"]
        for old, new in (
            ("a < b", "a > b"),
            ("List<List<T>>", "List<T>"),
            ("Y... ys", "Y ys"),
        ):
            with self.subTest(old=old):
                self.assertNotEqual(
                    facts(parse(text.encode())),
                    facts(parse(text.replace(old, new).encode())),
                )
        # The tree holds token indexes, not operators: only the tokens
        # tell `<` from `>`.
        self.assertEqual(
            facts(parse(text.encode()))[1],
            facts(parse(text.replace("a < b", "a > b").encode()))[1],
        )

    def test_the_comments_are_the_part_of_the_tree_that_follows_the_text(self):
        text = FIXTURES["statements"]
        before, after = parse(text.encode()), parse(
            spread(text, GAPS["comments"]).encode()
        )
        self.assertNotEqual(before.unit, after.unit)
        self.assertGreater(len(after.unit.comments), len(before.unit.comments))

    def test_a_shift_stays_a_shift_and_closing_brackets_stay_closed(self):
        text = "class A { List<List<A>> x; int y = a >> b >>> c; }"
        for what, gap in GAPS.items():
            with self.subTest(what=what):
                _same_under_layout(self, what, spread(text, gap), text)
        split = parse(b"class A { int y = a > > b; }")
        self.assertEqual(split.state, "not-parsed")
