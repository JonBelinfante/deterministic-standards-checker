# python-kind: test
"""Which of two leaf blocks a line gives (Markdown decision 001).

The rows are read as in `test_syntax_blocks`. The steps of `Leaves` are
tested here too, and that any text gives a document.
"""

import random
import unittest

from markdowncheck.syntax import blocks
from markdowncheck.syntax.cursor import Cursor
from tests.test_syntax_blocks import Table


class WithAParagraph(Table):
    """What can end an open paragraph, and what becomes a line of it."""

    def test_an_atx_heading_interrupts_it(self):
        self._assert_table(
            ("one\n# two", "p 1:1 [1:1 one] | atx1 2:1 [2:3 two]")
        )

    def test_a_thematic_break_interrupts_it(self):
        self._assert_table(
            ("one\n***", "p 1:1 [1:1 one] | hr 2:1"),
            ("a\n___\nb", "p 1:1 [1:1 a] | hr 2:1 | p 3:1 [3:1 b]"),
        )

    def test_a_setext_underline_comes_before_a_thematic_break(self):
        self._assert_table(
            ("one\n---", "setext2 1:1 [1:1 one]"),
            ("one\n- - -", "p 1:1 [1:1 one] | hr 2:1"),
        )

    def test_a_fence_interrupts_it(self):
        self._assert_table(
            ("one\n```\ntwo", "p 1:1 [1:1 one] | fence 2:1 ` {} [3:1 two]"),
            ("one\n~~~", "p 1:1 [1:1 one] | fence 2:1 ~ {}"),
        )

    def test_html_under_conditions_1_to_6_interrupts_it(self):
        starts = ["<pre>", "<!-- x", "<?x", "<!X", "<![CDATA[", "<div>"]
        self._assert_table(
            *(
                (f"one\n{start}", f"p 1:1 [1:1 one] | html 2:1 [2:1 {start}]")
                for start in starts
            )
        )

    def test_html_under_condition_7_does_not(self):
        self._assert_table(
            ("one\n<span>", "p 1:1 [1:1 one] [2:1 <span>]"),
            ("one\n</span>", "p 1:1 [1:1 one] [2:1 </span>]"),
        )

    def test_indented_code_does_not(self):
        self._assert_table(("one\n    two", "p 1:1 [1:1 one] [2:5 two]"))

    def test_a_link_definition_does_not(self):
        self._assert_table(("one\n[a]: /u", "p 1:1 [1:1 one] [2:1 [a]: /u]"))


class WithADefinition(Table):
    """A paragraph whose first lines are link reference definitions."""

    def test_an_underline_after_definitions_alone_is_text(self):
        self._assert_table(
            ("[a]: /u\n===", "def 1:1 {a} | p 2:1 [2:1 ===]"),
            ("[a]: /u\n--", "def 1:1 {a} | p 2:1 [2:1 --]"),
            ("[a]: /u\n===\nb", "def 1:1 {a} | p 2:1 [2:1 ===] [3:1 b]"),
        )

    def test_that_text_can_take_an_underline_of_its_own(self):
        self._assert_table(
            ("[a]: /u\n===\n===", "def 1:1 {a} | setext1 2:1 [2:1 ===]")
        )

    def test_a_thematic_break_after_definitions_alone_is_one(self):
        self._assert_table(
            ("[a]: /u\n---", "def 1:1 {a} | hr 2:1"),
            ("[a]: /u\n***", "def 1:1 {a} | hr 2:1"),
        )

    def test_an_underline_after_definitions_and_text_heads_the_text(self):
        self._assert_table(
            ("[a]: /u\none\n---", "def 1:1 {a} | setext2 2:1 [2:1 one]"),
            ('[a]: /u\n"one\n===', 'def 1:1 {a} | setext1 2:1 [2:1 "one]'),
        )

    def test_an_underline_cannot_be_the_destination(self):
        self._assert_table(("[a]:\n===", "setext1 1:1 [1:1 [a]:]"))

    def test_other_blocks_end_the_definitions(self):
        self._assert_table(
            ("[a]: /u\n# two", "def 1:1 {a} | atx1 2:1 [2:3 two]"),
            ("[a]: /u\n```", "def 1:1 {a} | fence 2:1 ` {}"),
            ("[a]: /u\n<div>", "def 1:1 {a} | html 2:1 [2:1 <div>]"),
            ("[a]: /u\n<span>", "def 1:1 {a} | p 2:1 [2:1 <span>]"),
            ("[a]: /u\n    two", "def 1:1 {a} | p 2:5 [2:5 two]"),
        )

    def test_a_block_that_interrupts_cuts_a_title_short(self):
        self._assert_table(
            ('[a]: /u "b\n# c"', 'p 1:1 [1:1 [a]: /u "b] | atx1 2:1 [2:3 c"]')
        )


class WithCode(Table):
    """What an open code block or HTML block keeps, and what ends it."""

    def test_a_fence_keeps_what_would_start_another_block(self):
        inside = ["# x", "***", "<div>", "[a]: /u", "==="]
        self._assert_table(
            *(
                (f"```\n{row}\n```", f"fence 1:1 ` {{}} [2:1 {row}]")
                for row in inside
            )
        )

    def test_html_keeps_what_would_start_another_block(self):
        inside = ["# x", "***", "```", "[a]: /u", "==="]
        self._assert_table(
            *(
                (f"<div>\n{row}", f"html 1:1 [1:1 <div>] [2:1 {row}]")
                for row in inside
            )
        )

    def test_a_line_that_is_not_indented_ends_indented_code(self):
        self._assert_table(
            ("    a\nb", "code 1:5 [1:5 a] | p 2:1 [2:1 b]"),
            ("    a\n# b", "code 1:5 [1:5 a] | atx1 2:1 [2:3 b]"),
            ("    a\n***", "code 1:5 [1:5 a] | hr 2:1"),
            ("    a\n```", "code 1:5 [1:5 a] | fence 2:1 ` {}"),
            ("    a\n<span>", "code 1:5 [1:5 a] | html 2:1 [2:1 <span>]"),
            ("    a\n===", "code 1:5 [1:5 a] | p 2:1 [2:1 ===]"),
            ("    a\n[b]: /u", "code 1:5 [1:5 a] | def 2:1 {b}"),
        )

    def test_indented_code_keeps_a_fence_and_html(self):
        self._assert_table(
            ("    a\n    ```", "code 1:5 [1:5 a] [2:5 ```]"),
            ("    a\n    <!--", "code 1:5 [1:5 a] [2:5 <!--]"),
        )

    def test_indented_code_can_follow_a_block_that_is_no_paragraph(self):
        self._assert_table(
            ("# a\n    b", "atx1 1:1 [1:3 a] | code 2:5 [2:5 b]"),
            ("***\n    b", "hr 1:1 | code 2:5 [2:5 b]"),
            ("a\n---\n    b", "setext2 1:1 [1:1 a] | code 3:5 [3:5 b]"),
            ("```\n```\n    b", "fence 1:1 ` {} | code 3:5 [3:5 b]"),
            ("<!---->\n    b", "html 1:1 [1:1 <!---->] | code 2:5 [2:5 b]"),
        )


class BetweenOtherBlocks(Table):
    """Precedence that no paragraph takes part in."""

    def test_an_atx_heading_comes_before_an_underline(self):
        self._assert_table(("a\n# ---", "p 1:1 [1:1 a] | atx1 2:1 [2:3 ---]"))

    def test_a_tilde_fence_takes_a_line_of_dashes_as_its_info(self):
        self._assert_table(("~~~ ---", "fence 1:1 ~ {---}"))

    def test_an_atx_heading_takes_a_fence_or_html_as_its_text(self):
        self._assert_table(
            ("# ```", "atx1 1:1 [1:3 ```]"),
            ("# <div>", "atx1 1:1 [1:3 <div>]"),
        )

    def test_html_takes_a_fence_on_its_first_line(self):
        self._assert_table(("<div> ```", "html 1:1 [1:1 <div> ```]"))

    def test_a_new_block_follows_each_one_that_ended_itself(self):
        self._assert_table(
            ("<?b ?>\n```\n```", "html 1:1 [1:1 <?b ?>] | fence 2:1 ` {}"),
            ("~~~\n~~~\n# c", "fence 1:1 ~ {} | atx1 3:1 [3:3 c]"),
            ("# c\n___", "atx1 1:1 [1:3 c] | hr 2:1"),
            ("___\n<!---->", "hr 1:1 | html 2:1 [2:1 <!---->]"),
        )

    def test_front_matter_is_a_break_and_a_setext_heading(self):
        self._assert_table(
            ("---\ntitle: x\n---\n", "hr 1:1 | setext2 2:1 [2:1 title: x]")
        )


class TheSteps(unittest.TestCase):
    """The steps of `Leaves`, which a container takes one at a time."""

    def test_no_open_block_takes_no_line(self):
        leaves = blocks.Leaves()
        self.assertFalse(leaves.continues(Cursor(1, "one")))

    def test_a_paragraph_is_open_until_something_ends_it(self):
        leaves = blocks.Leaves()
        self.assertFalse(leaves.in_paragraph)
        leaves.feed(Cursor(1, "one"))
        self.assertTrue(leaves.in_paragraph)
        leaves.feed(Cursor(2, ""))
        self.assertFalse(leaves.in_paragraph)

    def test_a_paragraph_emptied_by_an_underline_stays_open(self):
        leaves = blocks.Leaves()
        leaves.feed(Cursor(1, "[a]: /u"))
        self.assertFalse(leaves.starts(Cursor(2, "==")))
        self.assertTrue(leaves.in_paragraph)

    def test_a_line_can_be_read_from_a_place_in_it(self):
        leaves = blocks.Leaves()
        leaves.feed(Cursor(1, "> # one", 2, 2))
        (heading,) = leaves.close()
        self.assertEqual((heading.column, heading.text), (3, "one"))

    def test_indentation_is_counted_from_the_column_reached(self):
        leaves = blocks.Leaves()
        leaves.feed(Cursor(1, ">\t\tone", 1, 2))
        (code,) = leaves.close()
        self.assertEqual(code.column, 4)
        self.assertEqual(code.lines[0].text, "\tone")


class AnyText(unittest.TestCase):
    """Seeded random text gives a document and never an exception."""

    PIECES = (
        *("", " ", "    ", "\t", "\r", "\x00", "\xe9", "text"),
        *("#", "## ", "===", "---", "***", "_ _ _", "```", "~~~", "`"),
        *("<", "<div>", "</pre>", "<!--", "-->", "<?", "?>"),
        *("<![CDATA[", "]]>", "<a b='c'>"),
        *("[a]:", "[", "]", "\\", "(", ")", '"', "'", "/url"),
    )

    def test_random_text_gives_blocks_in_document_order(self):
        source = random.Random(20261217)
        for _ in range(3000):
            text = "\n".join(
                "".join(source.choices(self.PIECES, k=source.randrange(5)))
                for _ in range(source.randrange(9))
            )
            places = [node.line for node in blocks.parse(text).children]
            self.assertEqual(places, sorted(set(places)), repr(text))
