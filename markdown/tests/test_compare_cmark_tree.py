# python-kind: test
"""The projection of the parser's tree, as the oracle tool compares it.

cmark's side of the comparison is tested in `tests.test_compare_cmark`
(Markdown decision 007).
"""

import unittest

from markdowncheck.syntax import parse
from tools import oracle_blocks, oracle_tree


def _is(
    kind: str,
    detail: str,
    at: tuple[int, int, str],
    *inlines: str,
    depth: int = 0,
) -> oracle_blocks.Block:
    return oracle_blocks.Block(depth, kind, detail, *at, inlines)


def _ours(text: str) -> list[oracle_blocks.Block]:
    parsed = parse.parse(text.encode("utf-8"))
    assert parsed.document is not None
    return oracle_tree.project(parsed.document, parsed.decoded.text)


class ProjectingTheTree(unittest.TestCase):
    """A block of the parser's tree becomes one `Block`."""

    def test_an_atx_heading(self):
        self.assertEqual(
            _ours("## One\n"),
            [_is("heading", "level 2 atx", (1, 1, "#"), "text")],
        )

    def test_a_setext_heading(self):
        self.assertEqual(
            _ours("One\n===\n"),
            [_is("heading", "level 1 setext", (1, 1, "O"), "text")],
        )

    def test_both_fences(self):
        self.assertEqual(
            _ours("~~~\na\n~~~\n\n```\nb\n```\n"),
            [
                _is("code_block", "", (1, 1, "~")),
                _is("code_block", "", (5, 1, "`")),
            ],
        )

    def test_indented_code(self):
        self.assertEqual(
            _ours("      a\n"), [_is("code_block", "", (1, 7, "a"))]
        )

    def test_a_thematic_break_and_an_html_block(self):
        self.assertEqual(
            _ours("***\n\n<div>\na\n</div>\n"),
            [
                _is("thematic_break", "", (1, 1, "*")),
                _is("html_block", "", (3, 1, "<")),
            ],
        )

    def test_a_star_bullet_in_a_block_quote(self):
        self.assertEqual(
            _ours("> * a\n"),
            [
                _is("block_quote", "", (1, 1, ">")),
                _is("list", "bullet *", (1, 3, "*"), depth=1),
                _is("item", "", (1, 3, "*"), depth=2),
                _is("paragraph", "", (1, 5, "a"), "text", depth=3),
            ],
        )

    def test_an_ordered_list(self):
        found = _ours("3) a\n")[0]
        self.assertEqual(found, _is("list", "ordered from 3", (1, 1, "3")))

    def test_a_null_byte_is_read_as_the_replacement_character(self):
        self.assertEqual(_ours("\0a\n")[0].marker, "\ufffd")

    def test_deep_nesting_is_projected_without_recursion(self):
        depth = 5000
        found = _ours(">" * depth + " a\n")
        self.assertEqual(found[-1].depth, depth)


class LinkDefinitions(unittest.TestCase):
    """A definition is no block, and moves what follows it."""

    def _places(self, text: str) -> list[tuple[str, int]]:
        return [(block.kind, block.line) for block in _ours(text)]

    def test_definitions_alone_are_no_blocks(self):
        self.assertEqual(self._places("[a]: /a\n[b]: /b\n"), [])

    def test_a_paragraph_after_definitions_starts_at_the_first(self):
        self.assertEqual(
            self._places("[a]: /a\n[b]: /b\ntext\n"), [("paragraph", 1)]
        )

    def test_a_setext_heading_after_a_definition_starts_at_it(self):
        self.assertEqual(
            self._places("[a]: /a\ntext\n===\n"), [("heading", 1)]
        )

    def test_the_marker_is_read_at_the_definition(self):
        self.assertEqual(_ours("[a]: /a\ntext\n")[0].marker, "[")

    def test_a_definition_of_an_earlier_paragraph_moves_nothing(self):
        self.assertEqual(
            self._places("[a]: /a\n\ntext\n"), [("paragraph", 3)]
        )

    def test_only_the_definitions_of_its_own_paragraph_count(self):
        self.assertEqual(
            self._places("[a]: /a\n\n[b]: /b\ntext\n"), [("paragraph", 3)]
        )

    def test_a_blank_line_of_a_block_quote_separates(self):
        self.assertEqual(
            self._places("> [a]: /a\n>\n> text\n"),
            [("block_quote", 1), ("paragraph", 3)],
        )

    def test_an_atx_heading_after_a_definition_is_not_moved(self):
        self.assertEqual(self._places("[a]: /a\n# One\n"), [("heading", 2)])

    def test_a_paragraph_after_another_block_is_not_moved(self):
        self.assertEqual(
            self._places("[a]: /a\n***\ntext\n"),
            [("thematic_break", 2), ("paragraph", 3)],
        )


class TreeInlines(unittest.TestCase):
    """The inlines of the parser become their kinds, in order."""

    def test_each_text(self):
        cases = {
            "plain text\n": ("text",),
            "x *a* __b__ y\n": ("text",),
            "**`a`**\n": ("code",),
            "`a`\n`b`\n": ("code", "code"),
            "`a`\\\n`b`\n": ("code", "code"),
            "`a`  \n`b`\n": ("code", "code"),
            "a <b>\n": ("text", "html"),
            "<http://a.example>\n": ("autolink",),
            "[a `b`](/u)\n": ("link", "text", "code", "end of link"),
            "![[a](/u)](/i)\n": (
                "image",
                "link",
                "text",
                "end of link",
                "end of image",
            ),
            "[]()\n": ("link", "end of link"),
            "&amp; \\[\n": ("text",),
        }
        for text, kinds in cases.items():
            with self.subTest(text):
                self.assertEqual(_ours(text)[0].inlines, kinds)
