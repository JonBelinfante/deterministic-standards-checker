# python-kind: test
"""The leaf blocks of a document with no containers.

Each row of a table is the text of a file and the blocks it must give,
separated by ` | `. A block is its kind and the line and column it
starts at (C3), a label or info string in braces, and the lines of its
content, each as `[line:column text]`. A tab is one column (C2).
"""

import unittest

from markdowncheck.syntax import blocks, tree


_NAMES = {
    tree.Paragraph: "p",
    tree.ThematicBreak: "hr",
    tree.HtmlBlock: "html",
    tree.LinkDefinition: "def",
}


def _kind(node: tree.Node) -> str:
    if isinstance(node, tree.Heading):
        return f"{node.form}{node.level}"
    if isinstance(node, tree.CodeBlock):
        return "fence" if node.form == tree.FENCED else "code"
    return _NAMES[type(node)]


def _detail(node: tree.Node) -> str:
    if isinstance(node, tree.LinkDefinition):
        return f" {{{node.label}}}"
    if isinstance(node, tree.CodeBlock) and node.form == tree.FENCED:
        return f" {node.fence} {{{node.info}}}"
    return ""


def _block(node: tree.Node) -> str:
    content = "".join(
        f" [{row.line}:{row.column} {row.text}]"
        for row in getattr(node, "lines", ())
    )
    place = f"{node.line}:{node.column}"
    return f"{_kind(node)} {place}{_detail(node)}{content}"


def _read(text: str) -> str:
    return " | ".join(map(_block, blocks.parse(text).children))


class Table(unittest.TestCase):
    """A test case that compares texts with the blocks they give."""

    def _assert_table(self, *rows):
        for text, expected in rows:
            with self.subTest(text=text):
                self.assertEqual(_read(text), expected)


class Documents(unittest.TestCase):
    """The document itself, and the text of a heading."""

    def test_the_document_is_at_the_start_of_the_file(self):
        self.assertEqual(blocks.parse(""), tree.Document(1, 1))
        expected = tree.Document(1, 1, children=(tree.ThematicBreak(3, 1),))
        self.assertEqual(blocks.parse("\n\n***\n"), expected)

    def test_the_text_of_an_atx_heading(self):
        (heading,) = blocks.parse("##  Use  `x` &amp; *y*  ##").children
        self.assertEqual(heading.text, "Use  `x` &amp; *y*")

    def test_the_text_of_an_empty_heading(self):
        (heading,) = blocks.parse("# #").children
        self.assertEqual(heading.text, "")

    def test_the_text_of_a_setext_heading(self):
        (heading,) = blocks.parse("  one  \n   two \n---").children
        self.assertEqual(heading.text, "one  \ntwo")


class BlankLinesAndParagraphs(Table):
    """Lines of text, and the lines that end them."""

    def test_blank_lines_give_no_block(self):
        texts = ["", "\n", "\n\n\n", "   \n\t\n", "        "]
        self._assert_table(*((text, "") for text in texts))

    def test_paragraphs(self):
        self._assert_table(
            ("one", "p 1:1 [1:1 one]"),
            ("one\n", "p 1:1 [1:1 one]"),
            ("one\ntwo\n", "p 1:1 [1:1 one] [2:1 two]"),
            ("one\n\ntwo", "p 1:1 [1:1 one] | p 3:1 [3:1 two]"),
            ("one\n \t\ntwo", "p 1:1 [1:1 one] | p 3:1 [3:1 two]"),
            ("\n\none", "p 3:1 [3:1 one]"),
            ("   one", "p 1:4 [1:4 one]"),
            ("one\n      two", "p 1:1 [1:1 one] [2:7 two]"),
            ("one\n\t \ttwo", "p 1:1 [1:1 one] [2:4 two]"),
        )

    def test_trailing_spaces_stay_on_every_line_but_the_last(self):
        self._assert_table(
            ("one  \ntwo  \n", "p 1:1 [1:1 one  ] [2:1 two]"),
            ("one\t", "p 1:1 [1:1 one]"),
            ("a\tb", "p 1:1 [1:1 a\tb]"),
        )

    def test_only_a_line_feed_ends_a_line(self):
        self._assert_table(
            ("one\rtwo", "p 1:1 [1:1 one\rtwo]"),
            ("one\r\n", "p 1:1 [1:1 one\r]"),
            ("\r", "p 1:1 [1:1 \r]"),
            ("a\x0cb\x85c d", "p 1:1 [1:1 a\x0cb\x85c d]"),
        )

    def test_only_spaces_and_tabs_are_white_space(self):
        self._assert_table(
            ("\x0c", "p 1:1 [1:1 \x0c]"),
            ("\xa0", "p 1:1 [1:1 \xa0]"),
            ("\xa0# one", "p 1:1 [1:1 \xa0# one]"),
        )


class AtxHeadings(Table):
    """Headings opened with `#`."""

    def test_every_level_and_one_beyond(self):
        self._assert_table(
            ("# one", "atx1 1:1 [1:3 one]"),
            ("## one", "atx2 1:1 [1:4 one]"),
            ("### one", "atx3 1:1 [1:5 one]"),
            ("#### one", "atx4 1:1 [1:6 one]"),
            ("##### one", "atx5 1:1 [1:7 one]"),
            ("###### one", "atx6 1:1 [1:8 one]"),
            ("####### one", "p 1:1 [1:1 ####### one]"),
        )

    def test_what_must_follow_the_opening(self):
        self._assert_table(
            ("#5 bolt", "p 1:1 [1:1 #5 bolt]"),
            ("#hashtag", "p 1:1 [1:1 #hashtag]"),
            ("\\## one", "p 1:1 [1:1 \\## one]"),
            ("#\tone", "atx1 1:1 [1:3 one]"),
            ("#    one  ", "atx1 1:1 [1:6 one]"),
            ("#\xa0one", "p 1:1 [1:1 #\xa0one]"),
        )

    def test_indentation_up_to_three_and_one_beyond(self):
        self._assert_table(
            (" # one", "atx1 1:2 [1:4 one]"),
            ("  # one", "atx1 1:3 [1:5 one]"),
            ("   # one", "atx1 1:4 [1:6 one]"),
            ("    # one", "code 1:5 [1:5 # one]"),
            ("\t# one", "code 1:2 [1:2 # one]"),
        )

    def test_empty_headings(self):
        self._assert_table(
            ("#", "atx1 1:1"),
            ("## ", "atx2 1:1"),
            ("#\t", "atx1 1:1"),
            ("# #", "atx1 1:1"),
            ("### ###", "atx3 1:1"),
        )

    def test_closing_sequences(self):
        self._assert_table(
            ("## one ##", "atx2 1:1 [1:4 one]"),
            ("# one ##########", "atx1 1:1 [1:3 one]"),
            ("##### one ##", "atx5 1:1 [1:7 one]"),
            ("# one #   ", "atx1 1:1 [1:3 one]"),
            ("# one\t#\t", "atx1 1:1 [1:3 one]"),
            ("# one#", "atx1 1:1 [1:3 one#]"),
            ("# one # b", "atx1 1:1 [1:3 one # b]"),
            ("# one \\###", "atx1 1:1 [1:3 one \\###]"),
            ("# one #\\##", "atx1 1:1 [1:3 one #\\##]"),
            ("# one # #", "atx1 1:1 [1:3 one #]"),
            ("# #one", "atx1 1:1 [1:3 #one]"),
        )


class SetextHeadings(Table):
    """Headings made by an underline."""

    def test_both_levels(self):
        self._assert_table(
            ("one\n===", "setext1 1:1 [1:1 one]"),
            ("one\n=", "setext1 1:1 [1:1 one]"),
            ("one\n---", "setext2 1:1 [1:1 one]"),
            ("one\n-", "setext2 1:1 [1:1 one]"),
            ("one\n--", "setext2 1:1 [1:1 one]"),
            ("one\n==========  \t", "setext1 1:1 [1:1 one]"),
        )

    def test_the_heading_is_at_its_first_character(self):
        self._assert_table(
            ("\n   one\n===", "setext1 2:4 [2:4 one]"),
            ("one  \n  two \n---", "setext2 1:1 [1:1 one  ] [2:3 two]"),
            ("one\n    two\n---", "setext2 1:1 [1:1 one] [2:5 two]"),
        )

    def test_indentation_of_the_underline_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("one\n   ---", "setext2 1:1 [1:1 one]"),
            ("one\n    ---", "p 1:1 [1:1 one] [2:5 ---]"),
            ("one\n\t===", "p 1:1 [1:1 one] [2:2 ===]"),
        )

    def test_what_is_not_an_underline(self):
        self._assert_table(
            ("one\n= =", "p 1:1 [1:1 one] [2:1 = =]"),
            ("one\n=-=", "p 1:1 [1:1 one] [2:1 =-=]"),
            ("one\n=== two", "p 1:1 [1:1 one] [2:1 === two]"),
            ("one\n--- -", "p 1:1 [1:1 one] | hr 2:1"),
        )

    def test_an_underline_needs_an_open_paragraph(self):
        self._assert_table(
            ("===", "p 1:1 [1:1 ===]"),
            ("one\n\n===", "p 1:1 [1:1 one] | p 3:1 [3:1 ===]"),
            ("one\n\n---", "p 1:1 [1:1 one] | hr 3:1"),
            ("# one\n---", "atx1 1:1 [1:3 one] | hr 2:1"),
            ("```\none\n```\n---", "fence 1:1 ` {} [2:1 one] | hr 4:1"),
            ("    one\n---", "code 1:5 [1:5 one] | hr 2:1"),
        )

    def test_a_heading_ends_with_its_underline(self):
        self._assert_table(
            ("one\n---\ntwo", "setext2 1:1 [1:1 one] | p 3:1 [3:1 two]"),
            ("a\n---\nb\n===", "setext2 1:1 [1:1 a] | setext1 3:1 [3:1 b]"),
            ("one\n---\n---", "setext2 1:1 [1:1 one] | hr 3:1"),
        )


class ThematicBreaks(Table):
    """Lines of `*`, `-` or `_`."""

    def test_each_character_at_three_and_one_below(self):
        self._assert_table(
            ("***", "hr 1:1"),
            ("---", "hr 1:1"),
            ("___", "hr 1:1"),
            ("**", "p 1:1 [1:1 **]"),
            ("--", "p 1:1 [1:1 --]"),
            ("__", "p 1:1 [1:1 __]"),
            ("_" * 40, "hr 1:1"),
        )

    def test_spaces_and_tabs_between_and_after(self):
        self._assert_table(
            (" - - -", "hr 1:2"),
            ("**  * ** * ** * **", "hr 1:1"),
            ("-     -      -      -", "hr 1:1"),
            ("- - - -    ", "hr 1:1"),
            ("*\t*\t*\t", "hr 1:1"),
        )

    def test_nothing_else_may_be_on_the_line(self):
        self._assert_table(
            ("+++", "p 1:1 [1:1 +++]"),
            ("_ _ _ _ a", "p 1:1 [1:1 _ _ _ _ a]"),
            ("---a---", "p 1:1 [1:1 ---a---]"),
            ("**_", "p 1:1 [1:1 **_]"),
        )

    def test_indentation_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("   ***", "hr 1:4"), ("    ***", "code 1:5 [1:5 ***]")
        )


class FencedCode(Table):
    """Code between fences of backticks or tildes."""

    def test_both_characters_at_three_and_one_below(self):
        self._assert_table(
            ("```\none\n```", "fence 1:1 ` {} [2:1 one]"),
            ("~~~\none\n~~~", "fence 1:1 ~ {} [2:1 one]"),
            ("``\none", "p 1:1 [1:1 ``] [2:1 one]"),
            ("~~\none", "p 1:1 [1:1 ~~] [2:1 one]"),
            ("`~`\none", "p 1:1 [1:1 `~`] [2:1 one]"),
        )

    def test_info_strings(self):
        self._assert_table(
            ("```python\n```", "fence 1:1 ` {python}"),
            ("```  python  x \t\n```", "fence 1:1 ` {python  x}"),
            ("```\t\n```", "fence 1:1 ` {}"),
            ("~~~ a ` b ~~~\n~~~", "fence 1:1 ~ {a ` b ~~~}"),
            ("``` a ` b", "p 1:1 [1:1 ``` a ` b]"),
            ("``` one ```", "p 1:1 [1:1 ``` one ```]"),
        )

    def test_indentation_of_the_opening_up_to_three_and_one_beyond(self):
        self._assert_table(
            (" ```\n```", "fence 1:2 ` {}"),
            ("   ~~~\n~~~", "fence 1:4 ~ {}"),
            ("    ```", "code 1:5 [1:5 ```]"),
            ("\t```", "code 1:2 [1:2 ```]"),
        )

    def test_the_closing_fence(self):
        self._assert_table(
            ("````\n```\n````\nx", "fence 1:1 ` {} [2:1 ```] | p 4:1 [4:1 x]"),
            ("```\n`````  \t\nx", "fence 1:1 ` {} | p 3:1 [3:1 x]"),
            ("```\n~~~\n```", "fence 1:1 ` {} [2:1 ~~~]"),
            ("~~~\n```\n~~~", "fence 1:1 ~ {} [2:1 ```]"),
            ("```\n``` x\n```", "fence 1:1 ` {} [2:1 ``` x]"),
            ("```\n` ` `\n```", "fence 1:1 ` {} [2:1 ` ` `]"),
        )

    def test_indentation_of_the_closing_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("```\n   ```", "fence 1:1 ` {}"),
            ("```\n    ```", "fence 1:1 ` {} [2:1     ```]"),
            ("```\n\t```", "fence 1:1 ` {} [2:1 \t```]"),
            ("   ```\n```", "fence 1:4 ` {}"),
        )

    def test_a_fence_that_is_never_closed_runs_to_the_end(self):
        self._assert_table(
            ("```", "fence 1:1 ` {}"),
            ("```\n", "fence 1:1 ` {}"),
            ("```\na\n\n# b\n", "fence 1:1 ` {} [2:1 a] [3:1 ] [4:1 # b]"),
            ("~~~\none\n\n\n", "fence 1:1 ~ {} [2:1 one] [3:1 ] [4:1 ]"),
        )

    def test_content_loses_the_indentation_of_the_opening_and_no_more(self):
        self._assert_table(
            (
                "  ```\none\n one\n  one\n    one\n  ```",
                "fence 1:3 ` {} [2:1 one] [3:2 one] [4:3 one] [5:3   one]",
            ),
            ("```\n    one\n```", "fence 1:1 ` {} [2:1     one]"),
            (" ```\n\n```", "fence 1:2 ` {} [2:1 ]"),
            ("   ```\n  \n```", "fence 1:4 ` {} [2:3 ]"),
        )

    def test_a_tab_read_in_part_as_indentation_stays_in_the_content(self):
        self._assert_table(
            ("  ```\n\tone\n  ```", "fence 1:3 ` {} [2:1 \tone]"),
            ("  ```\n \tone\n  ```", "fence 1:3 ` {} [2:2 \tone]"),
            ("```\n\tone\n```", "fence 1:1 ` {} [2:1 \tone]"),
        )


class IndentedCode(Table):
    """Code made by indentation."""

    def test_four_columns_and_one_below(self):
        self._assert_table(
            ("    one", "code 1:5 [1:5 one]"), ("   one", "p 1:4 [1:4 one]")
        )

    def test_tab_stops_of_four(self):
        self._assert_table(
            ("\tone", "code 1:2 [1:2 one]"),
            (" \tone", "code 1:3 [1:3 one]"),
            ("  \tone", "code 1:4 [1:4 one]"),
            ("   \tone", "code 1:5 [1:5 one]"),
            ("\t\tone", "code 1:3 [1:2 \tone]"),
            ("  \t  one", "code 1:6 [1:4   one]"),
        )

    def test_the_block_is_at_the_first_character_after_its_indentation(self):
        self._assert_table(
            ("      one", "code 1:7 [1:5   one]"),
            ("      one\n    two", "code 1:7 [1:5   one] [2:5 two]"),
        )

    def test_blank_lines_inside_are_kept_and_at_the_end_are_not(self):
        self._assert_table(
            (
                "    one\n\n      \n  \n    two",
                "code 1:5 [1:5 one] [2:1 ] [3:5   ] [4:3 ] [5:5 two]",
            ),
            ("    one\n\n\n", "code 1:5 [1:5 one]"),
            ("    one\n      \n", "code 1:5 [1:5 one]"),
            ("    one\n\ntwo", "code 1:5 [1:5 one] | p 3:1 [3:1 two]"),
        )

    def test_trailing_spaces_of_code_are_kept(self):
        self._assert_table(("    one  ", "code 1:5 [1:5 one  ]"))
