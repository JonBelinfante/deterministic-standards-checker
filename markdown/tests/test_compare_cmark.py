# python-kind: test
"""The projections of the oracle tool, on cmark output written by hand.

No test needs cmark or the examples of the specification, and none holds
one of those examples (Markdown decision 007). The XML here is written
by hand, in the shape of `cmark --to xml --sourcepos`. The projection
of the parser's tree is tested in `tests.test_compare_cmark_tree`, and
how the tool runs in `tests.test_compare_cmark_run`.
"""

import unittest
from unittest import mock

from markdowncheck.syntax import parse
from tools import (
    compare_cmark,
    oracle_blocks,
    oracle_cmark,
    oracle_known,
    oracle_tree,
)


def _document(*blocks: str) -> str:
    head = '<?xml version="1.0" encoding="UTF-8"?>\n'
    head += '<!DOCTYPE document SYSTEM "CommonMark.dtd">\n'
    opening = '<document sourcepos="1:1-9:1" '
    opening += 'xmlns="http://commonmark.org/xml/1.0">\n'
    return head + opening + "\n".join(blocks) + "\n</document>\n"


def _element(name: str, inside: str, attributes: str = "") -> str:
    return f"<{name}{attributes}>{inside}</{name}>"


def _block(name: str, place: str, *inside: str, extra: str = "") -> str:
    attributes = f' sourcepos="{place}-9:9"{extra}'
    return _element(name, "".join(inside), attributes)


def _paragraph(place: str, *inlines: str) -> str:
    return _block("paragraph", place, *inlines)


def _text(literal: str) -> str:
    return _element("text", literal, ' xml:space="preserve"')


def _code(literal: str) -> str:
    return _element("code", literal, ' xml:space="preserve"')


def _html(literal: str) -> str:
    return _element("html_inline", literal, ' xml:space="preserve"')


def _link(destination: str, *inside: str) -> str:
    attributes = f' destination="{destination}" title=""'
    return _element("link", "".join(inside), attributes)


def _image(destination: str, *inside: str) -> str:
    attributes = f' destination="{destination}" title=""'
    return _element("image", "".join(inside), attributes)


_SOFT = "<softbreak />"
_HARD = "<linebreak />"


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


class ReadingTheXml(unittest.TestCase):
    """cmark's output is read as elements, without an XML library."""

    def test_elements_nest_as_written(self):
        xml = _document(_block("block_quote", "1:1", _paragraph("1:3")))
        root = oracle_cmark.read(xml)
        self.assertEqual(root.name, "document")
        self.assertEqual(root.children[0].name, "block_quote")
        self.assertEqual(root.children[0].children[0].name, "paragraph")

    def test_an_empty_element_holds_nothing(self):
        xml = _document(
            '<thematic_break sourcepos="1:1-1:3" />',
            _paragraph("2:1"),
        )
        names = [child.name for child in oracle_cmark.read(xml).children]
        self.assertEqual(names, ["thematic_break", "paragraph"])

    def test_text_is_decoded(self):
        xml = _document(_paragraph("1:1", _text("a &lt;b&gt; &amp;lt; c")))
        text = oracle_cmark.read(xml).children[0].children[0]
        self.assertEqual(text.literal, "a <b> &lt; c")

    def test_attributes_are_decoded(self):
        xml = _document(_paragraph("1:1", _link("/a?b&amp;c=&quot;d&quot;")))
        link = oracle_cmark.read(xml).children[0].children[0]
        self.assertEqual(link.attributes["destination"], '/a?b&c="d"')

    def test_a_declared_entity_is_not_expanded(self):
        xml = _document(_paragraph("1:1", _text("&xxe;")))
        text = oracle_cmark.read(xml).children[0].children[0]
        self.assertEqual(text.literal, "&xxe;")

    def test_what_cannot_be_read_is_refused(self):
        cases = {
            "nothing": "",
            "no root": "\n",
            "an element left open": "<document><paragraph></paragraph>",
            "the wrong closing": "<document></paragraph>",
            "a closing and no opening": "</document>",
            "two roots": "<document></document><document></document>",
            "another root": "<html></html>",
            "a broken tag": "<document></document><",
        }
        for name, xml in cases.items():
            with (
                self.subTest(name),
                self.assertRaises(oracle_blocks.NotRunError),
            ):
                oracle_cmark.read(xml)

    def test_a_block_with_no_position_is_refused(self):
        xml = _document("<paragraph></paragraph>")
        with self.assertRaisesRegex(
            oracle_blocks.NotRunError, "no position"):
            oracle_cmark.project(xml, "a\n")

    def test_an_inline_of_an_unknown_kind_is_refused(self):
        xml = _document(_paragraph("1:1", "<custom_inline />"))
        with self.assertRaisesRegex(
            oracle_blocks.NotRunError, "custom_inline"):
            oracle_cmark.project(xml, "a\n")


class ProjectingCmark(unittest.TestCase):
    """A block of cmark's tree becomes one `Block`."""

    def _one(self, text: str, block: str) -> oracle_blocks.Block:
        found = oracle_cmark.project(_document(block), text)
        self.assertEqual(len(found), 1)
        return found[0]

    def test_an_atx_heading(self):
        block = _block("heading", "1:1", _text("One"), extra=' level="2"')
        self.assertEqual(
            self._one("## One\n", block),
            _is("heading", "level 2 atx", (1, 1, "#"), "text"),
        )

    def test_a_setext_heading(self):
        block = _block("heading", "1:1", _text("One"), extra=' level="1"')
        self.assertEqual(
            self._one("One\n===\n", block),
            _is("heading", "level 1 setext", (1, 1, "O"), "text"),
        )

    def test_a_setext_heading_that_starts_with_a_hash(self):
        block = _block("heading", "1:1", _text("#5"), extra=' level="2"')
        found = self._one("#5\n---\n", block)
        self.assertEqual(found.detail, "level 2 setext")

    def test_a_star_bullet(self):
        xml = _document(_block("list", "1:1", extra=' type="bullet"'))
        found = oracle_cmark.project(xml, "* a\n")
        self.assertEqual(found[0], _is("list", "bullet *", (1, 1, "*")))

    def test_an_ordered_list(self):
        extra = ' type="ordered" start="3" delim="paren"'
        xml = _document(_block("list", "1:1", extra=extra))
        found = oracle_cmark.project(xml, "3) a\n")
        self.assertEqual(found[0].detail, "ordered from 3")
        self.assertEqual(found[0].marker, "3")

    def test_a_tilde_fence(self):
        block = _block("code_block", "1:1", "a\n")
        found = self._one("~~~\na\n~~~\n", block)
        self.assertEqual(found, _is("code_block", "", (1, 1, "~")))

    def test_indented_code_starts_after_all_its_indentation(self):
        found = self._one("      a\n", _block("code_block", "1:5", "  a\n"))
        self.assertEqual((found.line, found.column, found.marker), (1, 7, "a"))

    def test_a_column_of_bytes_becomes_a_column_of_code_points(self):
        found = self._one("\u00e9\u20ac x\n", _paragraph("1:7", _text("x")))
        self.assertEqual((found.column, found.marker), (4, "x"))

    def test_a_null_byte_is_counted_as_cmark_holds_it(self):
        found = self._one("\0 x\n", _paragraph("1:5", _text("x")))
        self.assertEqual((found.column, found.marker), (3, "x"))

    def test_a_line_that_the_source_does_not_have(self):
        found = self._one("a\rb\n", _paragraph("7:1", _text("b")))
        self.assertEqual((found.line, found.column, found.marker), (7, 1, ""))

    def test_depth_and_document_order(self):
        item = _block("item", "1:3", _paragraph("1:5", _text("a")))
        outer = _block(
            "block_quote",
            "1:1",
            _block("list", "1:3", item, extra=' type="bullet"'),
        )
        xml = _document(outer, _paragraph("3:1", _text("b")))
        found = oracle_cmark.project(xml, "> - a\n\nb\n")
        shape = [(block.depth, block.kind) for block in found]
        self.assertEqual(
            shape,
            [
                (0, "block_quote"),
                (1, "list"),
                (2, "item"),
                (3, "paragraph"),
                (0, "paragraph"),
            ],
        )

    def test_deep_nesting_is_read_without_recursion(self):
        depth = 5000
        opening = '<block_quote sourcepos="1:1-1:1">' * depth
        xml = _document(opening + "</block_quote>" * depth)
        found = oracle_cmark.project(xml, ">" * depth + "\n")
        self.assertEqual(found[-1].depth, depth - 1)


class CmarkInlines(unittest.TestCase):
    """The inlines of cmark become their kinds, in order."""

    def _kinds(self, text: str, *inlines: str) -> tuple[str, ...]:
        xml = _document(_paragraph("1:1", *inlines))
        return oracle_cmark.project(xml, text)[0].inlines

    def test_emphasis_is_taken_out_and_text_is_joined(self):
        strong = _element("strong", _text("b"))
        emphasis = _element("emph", _text("a") + strong)
        kinds = self._kinds("x *a**b*** y", _text("x "), emphasis, _text(" y"))
        self.assertEqual(kinds, ("text",))

    def test_emphasis_around_another_inline_leaves_that_inline(self):
        strong = _element("strong", _code("a"))
        self.assertEqual(self._kinds("**`a`**", strong), ("code",))

    def test_a_delimiter_that_opens_nothing_is_no_text(self):
        kinds = self._kinds("*`a`", _text("*"), _code("a"))
        self.assertEqual(kinds, ("code",))

    def test_line_breaks_between_inlines_are_no_text(self):
        for line_break in (_SOFT, _HARD):
            with self.subTest(line_break):
                kinds = self._kinds(
                    "`a`\n`b`", _code("a"), line_break, _code("b")
                )
                self.assertEqual(kinds, ("code", "code"))

    def test_inline_html(self):
        kinds = self._kinds("a <b>", _text("a "), _html("&lt;b&gt;"))
        self.assertEqual(kinds, ("text", "html"))

    def test_a_link_holds_its_text(self):
        link = _link("/u", _text("a "), _code("b"))
        self.assertEqual(
            self._kinds("[a `b`](/u)", link),
            ("link", "text", "code", "end of link"),
        )

    def test_an_image_holds_a_link(self):
        image = _image("/i", _link("/u", _text("a")))
        self.assertEqual(
            self._kinds("![[a](/u)](/i)", image),
            ("image", "link", "text", "end of link", "end of image"),
        )

    def test_an_autolink(self):
        link = _link("http://a.example", _text("http://a.example"))
        kinds = self._kinds("<http://a.example>", link)
        self.assertEqual(kinds, ("autolink",))

    def test_an_email_autolink(self):
        link = _link("mailto:a@b.example", _text("a@b.example"))
        self.assertEqual(self._kinds("<a@b.example>", link), ("autolink",))

    def test_a_link_to_its_own_text_is_a_link(self):
        link = _link("http://a.example", _text("http://a.example"))
        self.assertEqual(
            self._kinds("[http://a.example](http://a.example)", link),
            ("link", "text", "end of link"),
        )

    def test_a_link_with_other_text_is_a_link(self):
        link = _link("/u", _text("a"))
        self.assertEqual(
            self._kinds("<a> [a](/u)", link), ("link", "text", "end of link")
        )

    def test_a_link_with_no_text_is_a_link(self):
        link = _link("")
        self.assertEqual(self._kinds("[]()", link), ("link", "end of link"))

    def test_an_image_of_its_own_destination_is_an_image(self):
        image = _image("a:b", _text("a:b"))
        self.assertEqual(
            self._kinds("<a:b>", image), ("image", "text", "end of image")
        )


class TheTwoReadings(unittest.TestCase):
    """One document, parsed here and written by hand as cmark's."""

    text = (
        "# A *title*\n"
        "\n"
        "Read [the\n"
        "guide](/g) or <https://a.example> with `code`.\n"
        "\n"
        "1. one\n"
        "\n"
        "       code\n"
    )
    xml = _document(
        _block(
            "heading",
            "1:1",
            _text("A "),
            _element("emph", _text("title")),
            extra=' level="1"',
        ),
        _paragraph(
            "3:1",
            _text("Read "),
            _link("/g", _text("the"), _SOFT, _text("guide")),
            _text(" or "),
            _link("https://a.example", _text("https://a.example")),
            _text(" with "),
            _code("code"),
            _text("."),
        ),
        _block(
            "list",
            "6:1",
            _block(
                "item",
                "6:1",
                _paragraph("6:4", _text("one")),
                _block("code_block", "8:8", "code\n"),
            ),
            extra=' type="ordered" start="1" delim="period"',
        ),
    )

    def test_they_are_projected_alike(self):
        theirs = oracle_cmark.project(self.xml, self.text)
        self.assertEqual(_ours(self.text), theirs)
        self.assertIsNone(
            compare_cmark.first_difference(_ours(self.text), theirs)
        )

    def test_another_position_is_a_difference(self):
        moved = self.xml.replace('"3:1-', '"4:1-')
        found = compare_cmark.first_difference(
            _ours(self.text), oracle_cmark.project(moved, self.text)
        )
        self.assertIn("block 2", found)

    def test_another_heading_level_is_a_difference(self):
        other = self.xml.replace('level="1"', 'level="2"')
        found = compare_cmark.first_difference(
            _ours(self.text), oracle_cmark.project(other, self.text)
        )
        self.assertIn("level 2 atx", found)

    def test_another_inline_is_a_difference(self):
        other = self.xml.replace(_code("code"), _html("code"))
        found = compare_cmark.first_difference(
            _ours(self.text), oracle_cmark.project(other, self.text)
        )
        self.assertIn("html", found)

    def test_a_block_that_one_side_lacks_is_a_difference(self):
        ours = _ours(self.text)
        self.assertIn(
            "cmark:  no block",
            compare_cmark.first_difference(ours, ours[:-1]),
        )
        self.assertIn(
            "parser: no block",
            compare_cmark.first_difference(ours[:-1], ours),
        )


class KnownDifferences(unittest.TestCase):
    """Each known difference applies to the inputs that can show it."""

    def test_every_entry_has_a_name_and_a_reason(self):
        for known in oracle_known.KNOWN:
            with self.subTest(known.name):
                self.assertTrue(known.name and known.reason)
        for name, reason in oracle_known.PROJECTED:
            with self.subTest(name):
                self.assertTrue(name and reason)

    def test_the_inputs_that_can_show_each(self):
        cases = {
            "a\rb\n": "a lone CR",
            "[\u00c9t\u00e9]\n\n[\u00e9t\u00e9]: /u\n": (
                "a label with non-ASCII letters"
            ),
            "[x][SS]\n\n[\u1e9e]: /u\n": "a label with non-ASCII letters",
            "[guide][ ]\n": "a label of white space after link text",
            "[guide][\n]\n": "a label of white space after link text",
            "[a](" + "(" * 32 + ")" * 33 + "\n": (
                "parentheses at the nesting limit"
            ),
            "---\ntitle: A\n---\n# A\n": "front matter",
            "<pre/>\n": "a self-closing tag of a literal element",
            "> <SCRIPT/>  \n": "a self-closing tag of a literal element",
        }
        for text, name in cases.items():
            with self.subTest(text):
                self.assertEqual(oracle_known.excuse(text, None), name)

    def test_inputs_that_show_none(self):
        cases = [
            "# A title\n\nText.\n",
            "[guide][]\n",
            "[guide][notes]\n\n[NOTES]: /u\n",
            "[\u00e9t\u00e9]\n\n[\u00e9t\u00e9]: /u\n",
            "[\u00c9t\u00e9]\n\nno definition\n",
            "[a](" + "(" * 8 + ")" * 9 + "\n",
            "---\ntitle: A\n",
            "<pre>\n",
            "<div/>\n",
            "see <pre/> here\n",
        ]
        for text in cases:
            with self.subTest(text):
                self.assertIsNone(oracle_known.excuse(text, None))

    def test_an_example_is_excused_by_its_number(self):
        with mock.patch.dict(oracle_known.EXAMPLES, {7: "recorded"}):
            self.assertEqual(oracle_known.excuse("a\n", 7), "recorded")
            self.assertIsNone(oracle_known.excuse("a\n", 8))
            self.assertIsNone(oracle_known.excuse("a\n", None))
