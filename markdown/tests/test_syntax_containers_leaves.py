# python-kind: test
"""The leaf blocks inside containers, and the lines of their content.

The rows are read as in `test_syntax_containers`.
"""

import unittest

from markdowncheck.syntax import blocks
from markdowncheck.syntax.cursor import Cursor
from tests.test_syntax_containers import Table



class LeavesInside(Table):
    """Each leaf block of the document, inside a container."""

    def test_atx_headings(self):
        self._assert_table(
            ("> ## one ##", "quote 1:1 ( atx2 1:3 [1:6 one] )"),
            ("- #", "- 1:1 ( li 1:1 ( atx1 1:3 ) )"),
        )

    def test_setext_headings(self):
        self._assert_table(
            ("> one\n> ---", "quote 1:1 ( setext2 1:3 [1:3 one] )"),
            ("- one\n  ===", "- 1:1 ( li 1:1 ( setext1 1:3 [1:3 one] ) )"),
            (
                "> - a\n>   b\n>   --",
                "quote 1:1 ( - 1:3 ( li 1:3 ( setext2 1:5 [1:5 a] [2:5 b] ) "
                ") )",
            ),
        )

    def test_thematic_breaks(self):
        self._assert_table(
            (">  ___", "quote 1:1 ( hr 1:4 )"),
            (
                "1. a\n\n   ***",
                "ol1 1:1 ( li 1:1 ( p 1:4 [1:4 a] | hr 3:4 ) )",
            ),
        )

    def test_indented_code(self):
        self._assert_table(
            (">     one", "quote 1:1 ( code 1:7 [1:7 one] )"),
            (
                "- a\n\n      one\n      two",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] | code 3:7 [3:7 one] [4:7 "
                "two] ) )",
            ),
            (
                "- a\n\n     one",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] | p 3:6 [3:6 one] ) )",
            ),
        )

    def test_blank_lines_in_indented_code_in_an_item(self):
        self._assert_table(
            (
                "-     one\n\n        \n      two",
                "- 1:1 ( li 1:1 ( code 1:7 [1:7 one] [2:1 ] [3:7   ] [4:7 "
                "two] ) )",
            ),
        )

    def test_html_blocks(self):
        self._assert_table(
            (
                "> <div>\n> text",
                "quote 1:1 ( html 1:3 [1:3 <div>] [2:3 text] )",
            ),
            (
                "- <!-- a\n  b -->\n  c",
                "- 1:1 ( li 1:1 ( html 1:3 [1:3 <!-- a] [2:3 b -->] | p 3:3 "
                "[3:3 c] ) )",
            ),
        )

    def test_html_ends_with_its_container(self):
        self._assert_table(
            (
                "> <!-- a\nb -->",
                "quote 1:1 ( html 1:3 [1:3 <!-- a] ) | p 2:1 [2:1 b -->]",
            ),
        )

    def test_link_definitions(self):
        self._assert_table(
            (
                "> [a]: /u\n> [b]: /v",
                "quote 1:1 ( def 1:3 {a} | def 2:3 {b} )",
            ),
            ("- [a]:\n  /u", "- 1:1 ( li 1:1 ( def 1:3 {a} ) )"),
        )

    def test_paragraphs_record_the_column_of_every_line(self):
        self._assert_table(
            (
                "- one\n     two\nthree",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] [2:6 two] [3:1 three] ) )",
            ),
            (
                "> one  \n>    two  ",
                "quote 1:1 ( p 1:3 [1:3 one  ] [2:6 two] )",
            ),
        )


class FencedContent(Table):
    """The content lines of a fence, and the column each starts at."""

    def test_in_a_quote(self):
        self._assert_table(
            (
                "> ```py\n> a\n>   b\n>c\n> ```",
                "quote 1:1 ( fence 1:3 ` {py} [2:3 a] [3:3   b] [4:2 c] )",
            ),
        )

    def test_a_blank_line_of_content_in_a_quote(self):
        self._assert_table(
            (
                "> ~~~\n>\n> \n>   \n> ~~~",
                "quote 1:1 ( fence 1:3 ~ {} [2:2 ] [3:3 ] [4:3   ] )",
            ),
        )

    def test_in_an_item(self):
        self._assert_table(
            (
                "1.  ```\n    a\n      b\n    ```",
                "ol1 1:1 ( li 1:1 ( fence 1:5 ` {} [2:5 a] [3:5   b] ) )",
            ),
            (
                "- ```\n\n       \n  ```",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:1 ] [3:3      ] ) )",
            ),
        )

    def test_the_indentation_of_the_fence_goes_after_the_containers(self):
        self._assert_table(
            (
                ">   ```\n> a\n>  b\n>     c\n>   ```",
                "quote 1:1 ( fence 1:5 ` {} [2:3 a] [3:4 b] [4:5   c] )",
            ),
            (
                "-   x\n\n      ```\n      a\n        b\n      ```",
                "- 1:1 ( li 1:1 ( p 1:5 [1:5 x] | fence 3:7 ` {} [4:7 a] "
                "[5:7   b] ) )",
            ),
        )

    def test_the_closing_fence_is_read_inside_the_container(self):
        self._assert_table(
            (
                "> ```\n>    ```\n> x",
                "quote 1:1 ( fence 1:3 ` {} | p 3:3 [3:3 x] )",
            ),
            ("> ```\n>     ```", "quote 1:1 ( fence 1:3 ` {} [2:3     ```] )"),
            (
                "- ```\n  > ```\n  ```",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:3 > ```] ) )",
            ),
        )

    def test_a_fence_that_is_never_closed_ends_with_its_quote(self):
        self._assert_table(
            (
                "> ```\n> a\nb",
                "quote 1:1 ( fence 1:3 ` {} [2:3 a] ) | p 3:1 [3:1 b]",
            ),
            (
                "> ```\n> a\n\n> b",
                "quote 1:1 ( fence 1:3 ` {} [2:3 a] ) | quote 4:1 ( p 4:3 "
                "[4:3 b] )",
            ),
        )

    def test_a_fence_that_is_never_closed_ends_with_its_item(self):
        self._assert_table(
            (
                "- ```\n  a\n- b",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:3 a] ) | li 3:1 ( p 3:3 "
                "[3:3 b] ) )",
            ),
            (
                "- ```\n  a\n```",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:3 a] ) ) | fence 3:1 ` {}",
            ),
        )

    def test_a_marker_in_the_content_is_content(self):
        self._assert_table(
            (
                "```\n> a\n- b\n1. c\n```",
                "fence 1:1 ` {} [2:1 > a] [3:1 - b] [4:1 1. c]",
            ),
            (
                "> ```\n> > a\n> - b",
                "quote 1:1 ( fence 1:3 ` {} [2:3 > a] [3:3 - b] )",
            ),
        )


class TabsReadInPart(Table):
    """A tab that is part indentation, part content, stays whole."""

    def test_the_column_after_a_quote_marker(self):
        self._assert_table(
            (">\t\tone", "quote 1:1 ( code 1:4 [1:3 ~\tone] )"),
            (
                "> ```\n>\tone\n> ```",
                "quote 1:1 ( fence 1:3 ` {} [2:2 ~\tone] )",
            ),
            (
                "> <!--\n>\t-->",
                "quote 1:1 ( html 1:3 [1:3 <!--] [2:2 ~\t-->] )",
            ),
        )

    def test_the_indentation_of_an_item(self):
        self._assert_table(
            (
                "- ```\n\tone\n  ```",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:1 ~\tone] ) )",
            ),
            ("-\t\tone", "- 1:1 ( li 1:1 ( code 1:4 [1:3 ~\tone] ) )"),
        )

    def test_the_indentation_of_a_fence(self):
        self._assert_table(
            ("  ```\n\tone\n  ```", "fence 1:3 ` {} [2:1 ~\tone]"),
            ("  ```\n \tone\n  ```", "fence 1:3 ` {} [2:2 ~\tone]"),
        )

    def test_a_tab_read_whole_as_indentation_is_left_out(self):
        self._assert_table(
            (
                "- ```\n  \tone\n  ```",
                "- 1:1 ( li 1:1 ( fence 1:3 ` {} [2:3 \tone] ) )",
            ),
            (
                "-   ```\n\tone\n    ```",
                "- 1:1 ( li 1:1 ( fence 1:5 ` {} [2:2 one] ) )",
            ),
        )

    def test_a_tab_of_which_nothing_was_read_is_not_marked(self):
        self._assert_table(
            ("```\n\tone\n```", "fence 1:1 ` {} [2:1 \tone]"),
            (
                "> ```\n> \tone\n> ```",
                "quote 1:1 ( fence 1:3 ` {} [2:3 \tone] )",
            ),
            (" ```\n \tone\n ```", "fence 1:2 ` {} [2:2 \tone]"),
        )



class TheLeaves(unittest.TestCase):
    """What the containers ask of `blocks.Leaves`."""

    def test_a_line_that_may_be_lazy_starts_no_html_under_condition_7(self):
        leaves = blocks.Leaves()
        self.assertFalse(leaves.starts(Cursor(1, "<span>"), maybe_lazy=True))
        self.assertTrue(leaves.starts(Cursor(1, "<div>"), maybe_lazy=True))

    def test_empty_until_a_block_starts(self):
        for text in ("one", "***", "```", "[a]: /u"):
            with self.subTest(text=text):
                leaves = blocks.Leaves()
                self.assertTrue(leaves.empty)
                leaves.feed(Cursor(1, text))
                self.assertFalse(leaves.empty)

    def test_a_blank_line_starts_nothing(self):
        leaves = blocks.Leaves()
        leaves.feed(Cursor(1, "  "))
        self.assertTrue(leaves.empty)
