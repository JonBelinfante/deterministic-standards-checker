# python-kind: test
"""Raw inline HTML, deep and unclosed input, and random text.

The rows are read as in `test_syntax_inlines`. Nothing recurses over the
depth of the input (Markdown decision 010), and seeded random text gives
inlines that stand where they say.
"""

import random
import unittest

from markdowncheck.syntax import tree
from tests.test_syntax_inlines import Table, blocks_of, walk

DEPTH = 10_000
# An image keeps its description as written, so nested images cost the
# square of their depth. This is past the interpreter's recursion limit.
IMAGE_DEPTH = 2_000
RANDOM_CASES = 3_000


class Tags(Table):
    """Open and closing tags of raw inline HTML."""

    def test_an_open_tag(self):
        self._assert_html("<b>", "<x-1>", "<B>", "<br/>", "<br />", "<a  >")

    def test_attributes(self):
        self._assert_html(
            "<a href=x>",
            "<a href = 'x y'>",
            '<a href="<x>" _b :c.d-e=f hidden>',
            "<a b='' c=\"\"/>",
            "<a b=c/>",
        )

    def test_a_tag_may_hold_a_line_ending(self):
        self._assert_html("<a\nb>", "<a b\n=c>", "<a b=\nc>", "<a b='\n'>")

    def test_the_end_of_a_tag_may_stand_on_the_next_line(self):
        # Indented, or the `>` would start a block quote.
        self._assert_table(
            ("a <b\n    >", "t 1:1 {a }, html 1:3 {<b\n>}"),
            ("a </b\n    >", "t 1:1 {a }, html 1:3 {</b\n>}"),
        )

    def test_what_is_no_open_tag(self):
        self._assert_text(
            "<1>",
            "< a>",
            "<a_b>",
            "<a b='c'd>",
            "<a b=>",
            "<a b=c`d>",
            "<a *b>",
            "<a b='c>",
            "<a",
            "<>",
            "a < b",
        )

    def test_a_closing_tag(self):
        self._assert_html("</b>", "</b >", "</X-1\t>")

    def test_what_is_no_closing_tag(self):
        self._assert_text("</b c>", "</ b>", "</1>", "</b/>", "</b", "</>")

    def test_an_opening_and_a_closing_tag_are_two_elements(self):
        self._assert_table(
            (
                "<b>x</b> y",
                "html 1:1 {<b>}, t 1:4 {x}, html 1:5 {</b>}, t 1:9 { y}",
            )
        )


class Comments(Table):
    """HTML comments, in the three forms of CommonMark 0.31.2."""

    def test_a_comment(self):
        self._assert_html(
            "<!-- a -->", "<!---->", "<!-- a -- b --->", "<!--a\nb-->"
        )

    def test_the_two_short_comments(self):
        self._assert_table(
            ("a <!--> b -->", "t 1:1 {a }, html 1:3 {<!-->}, t 1:8 { b -->}"),
            (
                "a <!---> b -->",
                "t 1:1 {a }, html 1:3 {<!--->}, t 1:9 { b -->}",
            ),
        )

    def test_it_ends_at_the_first_closing(self):
        self._assert_table(
            (
                "a <!-- b --> c -->",
                "t 1:1 {a }, html 1:3 {<!-- b -->}, t 1:13 { c -->}",
            )
        )

    def test_a_comment_that_nothing_closes_is_text(self):
        self._assert_table(
            ("a <!-- b <!-- c", "t 1:1 {a <!-- b <!-- c}"),
            ("a <!-- b <i>", "t 1:1 {a <!-- b }, html 1:10 {<i>}"),
        )


class OtherHtml(Table):
    """Processing instructions, declarations and CDATA sections."""

    def test_a_processing_instruction(self):
        self._assert_html("<?php echo 1 ?>", "<??>", "<?a\n?>", "<?a > b?>")

    def test_a_processing_instruction_that_nothing_closes(self):
        self._assert_text("a <?b <?c", "a <?>")

    def test_a_declaration(self):
        self._assert_html("<!DOCTYPE html>", "<!x>", "<!a\nb>")

    def test_what_is_no_declaration(self):
        self._assert_text("a <!x <!y", "a <!1>", "a <!>", "a <! x>")

    def test_a_cdata_section(self):
        self._assert_html(
            "<![CDATA[x]]>", "<![CDATA[]]>", "<![CDATA[a > ]\n]]>"
        )

    def test_what_is_no_cdata_section(self):
        self._assert_text(
            "a <![CDATA[x]> <![CDATA[y", "a <![cdata[x]]>", "a <![CDAT[x]]>"
        )

    def test_one_kind_that_nothing_closes_leaves_the_others(self):
        self._assert_table(
            (
                "a <?b <!-- c -->",
                "t 1:1 {a <?b }, html 1:7 {<!-- c -->}",
            )
        )


class Depth(unittest.TestCase):
    """Nothing recurses over the depth of the input (decision 010)."""

    def test_brackets_that_are_never_closed(self):
        text = "[" * DEPTH + "a"
        (nodes,) = blocks_of(text)
        self.assertEqual(nodes, (tree.Text(1, 1, text),))

    def test_links_inside_links(self):
        text = "[" * DEPTH + "a" + "](b)" * DEPTH
        (nodes,) = blocks_of(text)
        kinds = [type(node) for node in walk(nodes)]
        self.assertEqual(kinds, [tree.Text, tree.Link, tree.Text, tree.Text])

    def test_images_inside_images(self):
        text = "![" * IMAGE_DEPTH + "a" + "](b)" * IMAGE_DEPTH
        (nodes,) = blocks_of(text)
        kinds = [type(node) for node in walk(nodes)]
        self.assertEqual(kinds, [tree.Image] * IMAGE_DEPTH + [tree.Text])

    def test_runs_of_backticks_of_many_lengths(self):
        text = " ".join("`" * length for length in range(1, 600))
        (nodes,) = blocks_of("a " + text)
        self.assertEqual(nodes, (tree.Text(1, 1, "a " + text),))

    def test_destinations_whose_parentheses_are_never_closed(self):
        text = "[a](b" * (2 * DEPTH)
        (nodes,) = blocks_of(text)
        self.assertEqual(nodes, (tree.Text(1, 1, text),))

    def test_elements_that_are_never_closed(self):
        for opener in ("<!--x", "<?x", "<![CDATA[", "<!x"):
            with self.subTest(opener=opener):
                text = "a " + opener * DEPTH
                (nodes,) = blocks_of(text)
                self.assertEqual(nodes, (tree.Text(1, 1, text),))


_PIECES = (
    "a", "word", " ", "\n", "\n> ", "\n\n", "\t", "é", "\\", "`", "``",
    "<", ">", "</", "[", "]", "![", "!", "(", ")", "[]", "][", "](", '"',
    "'", "=", "/", ":", "@", "-", "#", "*", "<!--", "-->", "<!-->", "<?",
    "?>", "<![CDATA[", "]]>", "<!X", "<i>", "</i>", "<a b='c'>", "<ab:c>",
    "<x@y.z>", "http://x", "[r]", "[r]: /u\n", "\n\n[R]: <v>\n",
)
_VERBATIM = (tree.Text, tree.CodeSpan, tree.Autolink, tree.HtmlInline)
_FIRST = {tree.Link: "[", tree.Image: "!"}


class AnyText(unittest.TestCase):
    """Seeded random text gives inlines that are where they say."""

    def _as_written(self, lines, node):
        if not isinstance(node, _VERBATIM):
            return _FIRST[type(node)]
        first, *rest = node.text.split("\n")
        for offset, piece in enumerate(rest, start=1):
            # A later line of the inline is the end of its line's start.
            self.assertIn(piece, lines[node.line - 1 + offset])
        return first

    def _check(self, text):
        lines = text.split("\n")
        places = []
        for nodes in blocks_of(text):
            for node in walk(nodes):
                written = self._as_written(lines, node)
                at = node.column - 1
                found = lines[node.line - 1][at : at + len(written)]
                self.assertEqual(found, written, text)
                places.append((node.line, node.column))
        self.assertEqual(places, sorted(set(places)), text)

    def test_every_inline_is_at_its_place_and_in_order(self):
        source = random.Random(5)
        for _ in range(RANDOM_CASES):
            size = source.randint(1, 24)
            self._check("".join(source.choices(_PIECES, k=size)))
