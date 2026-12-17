# python-kind: test
"""Block quotes, lists and list items, and the leaves inside them.

Each row of a table is the text of a file and the blocks it must give,
separated by ` | `. A container is its kind, the line and column it
starts at (C3) and its blocks in round brackets: `quote`, `li`, a
bullet list as its bullet, and an ordered list as `ol` and its start
number. A leaf is its kind and position, a label or info string in
braces, and the lines of its content, each as `[line:column text]`. A
`~` before the text of a line says that it starts with a tab read in
part. A tab is one column (C2).
"""

import random
import unittest

from markdowncheck.syntax import (
    blocks,
    containers,
    list_items,
    quotes,
    tree,
)
from markdowncheck.syntax.cursor import Cursor


_NAMES = {
    tree.Paragraph: "p",
    tree.ThematicBreak: "hr",
    tree.HtmlBlock: "html",
    tree.LinkDefinition: "def",
    tree.BlockQuote: "quote",
    tree.ListItem: "li",
}


def _kind(node: tree.Node) -> str:
    if isinstance(node, tree.Heading):
        return f"{node.form}{node.level}"
    if isinstance(node, tree.CodeBlock):
        return "fence" if node.form == tree.FENCED else "code"
    if isinstance(node, tree.List):
        return node.bullet or f"ol{node.start}"
    return _NAMES[type(node)]


def _detail(node: tree.Node) -> str:
    if isinstance(node, tree.LinkDefinition):
        return f" {{{node.label}}}"
    if isinstance(node, tree.CodeBlock) and node.form == tree.FENCED:
        return f" {node.fence} {{{node.info}}}"
    return ""


def _line(row: tree.Line) -> str:
    mark = "~" if row.split_tab else ""
    return f" [{row.line}:{row.column} {mark}{row.text}]"


def _block(node: tree.Node) -> str:
    content = "".join(map(_line, getattr(node, "lines", ())))
    inside = f" ({_blocks(node)} )" if node.children else ""
    place = f"{node.line}:{node.column}"
    return f"{_kind(node)} {place}{_detail(node)}{content}{inside}"


def _blocks(node: tree.Node) -> str:
    # The trees of the tables are shallow, so this may recurse.
    return " |".join(f" {_block(child)}" for child in node.children)


def _read(text: str) -> str:
    return _blocks(containers.parse(text)).removeprefix(" ")


class Table(unittest.TestCase):
    """A test case that compares texts with the blocks they give."""

    def _assert_table(self, *rows):
        for text, expected in rows:
            with self.subTest(text=text):
                self.assertEqual(_read(text), expected)



class BlockQuotes(Table):
    """The `>` marker, on a first line and on the lines after it."""

    def test_a_quote_and_the_space_after_its_marker(self):
        self._assert_table(
            ("> one", "quote 1:1 ( p 1:3 [1:3 one] )"),
            (">one", "quote 1:1 ( p 1:2 [1:2 one] )"),
            (">   one", "quote 1:1 ( p 1:5 [1:5 one] )"),
            (">\tone", "quote 1:1 ( p 1:3 [1:3 one] )"),
        )

    def test_an_empty_quote(self):
        self._assert_table(
            (">", "quote 1:1"),
            ("> ", "quote 1:1"),
            (">\n>   \n>", "quote 1:1"),
        )

    def test_indentation_of_the_marker_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("   > one", "quote 1:4 ( p 1:6 [1:6 one] )"),
            ("    > one", "code 1:5 [1:5 > one]"),
            ("\t> one", "code 1:2 [1:2 > one]"),
        )

    def test_the_marker_of_a_later_line_at_three_and_one_beyond(self):
        self._assert_table(
            (
                "> # a\n   > # b",
                "quote 1:1 ( atx1 1:3 [1:5 a] | atx1 2:6 [2:8 b] )",
            ),
            (
                "> # a\n    > b",
                "quote 1:1 ( atx1 1:3 [1:5 a] ) | code 2:5 [2:5 > b]",
            ),
        )

    def test_one_quote_takes_every_line_with_a_marker(self):
        self._assert_table(
            ("> one\n> two", "quote 1:1 ( p 1:3 [1:3 one] [2:3 two] )"),
            (
                "> one\n>\n> two",
                "quote 1:1 ( p 1:3 [1:3 one] | p 3:3 [3:3 two] )",
            ),
        )

    def test_a_blank_line_without_a_marker_ends_the_quote(self):
        self._assert_table(
            (
                "> one\n\n> two",
                "quote 1:1 ( p 1:3 [1:3 one] ) | quote 3:1 ( p 3:3 [3:3 two] "
                ")",
            ),
            (
                "> one\n \t\ntwo",
                "quote 1:1 ( p 1:3 [1:3 one] ) | p 3:1 [3:1 two]",
            ),
        )

    def test_a_quote_interrupts_a_paragraph(self):
        self._assert_table(
            ("one\n> two", "p 1:1 [1:1 one] | quote 2:1 ( p 2:3 [2:3 two] )")
        )

    def test_nested_quotes(self):
        self._assert_table(
            ("> > one", "quote 1:1 ( quote 1:3 ( p 1:5 [1:5 one] ) )"),
            (
                ">>> one",
                "quote 1:1 ( quote 1:2 ( quote 1:3 ( p 1:5 [1:5 one] ) ) )",
            ),
            (
                "> one\n> > two",
                "quote 1:1 ( p 1:3 [1:3 one] | quote 2:3 ( p 2:5 [2:5 two] ) "
                ")",
            ),
            (
                "> > one\n>\n> two",
                "quote 1:1 ( quote 1:3 ( p 1:5 [1:5 one] ) | p 3:3 [3:3 two] "
                ")",
            ),
        )


class TheMarkers(unittest.TestCase):
    """The two readers of markers, at any place in a line."""

    def test_no_quote_marker(self):
        self.assertIsNone(quotes.after_marker(Cursor(1, "one")))
        self.assertIsNone(quotes.after_marker(Cursor(1, "    >")))
        self.assertIsNone(quotes.after_marker(Cursor(1, "")))

    def test_a_quote_marker_reads_one_column_after_it(self):
        line = ">\tone"
        after = quotes.after_marker(Cursor(1, line))
        self.assertEqual(after, Cursor(1, line, 1, 2))
        self.assertTrue(after.split)

    def test_an_item_in_the_middle_of_a_line(self):
        line = "> 12)  one"
        opening = list_items.opening(
            Cursor(1, line, 2, 2), in_paragraph=False
        )
        self.assertEqual(
            opening, list_items.Opening(2, ")", 12, 5, Cursor(1, line, 7, 7))
        )

    def test_no_item(self):
        for text in ("one", "    - one", "-one", ""):
            with self.subTest(text=text):
                self.assertIsNone(
                    list_items.opening(Cursor(1, text), in_paragraph=False)
                )


class Documents(unittest.TestCase):
    """The document itself."""

    def test_an_empty_document(self):
        self.assertEqual(containers.parse(""), tree.Document(1, 1))
        self.assertEqual(containers.parse("\n \n"), tree.Document(1, 1))

    def test_a_document_with_no_container_is_read_as_its_leaves(self):
        text = "# a\n\nb\nc\n===\n\n    d\n~~~\ne\n~~~\n<div>\n\n[f]: /g\n___"
        self.assertEqual(containers.parse(text), blocks.parse(text))


class Depth(unittest.TestCase):
    """Nesting far beyond what recursion could follow (decision 010)."""

    DEPTH = 3000

    def _innermost(self, text: str) -> tuple[int, tree.Node]:
        depth, node = 0, containers.parse(text)
        while node.children:
            depth, node = depth + 1, node.children[0]
        return depth, node

    def test_quotes(self):
        depth, node = self._innermost(">" * self.DEPTH + " one\ntwo")
        self.assertEqual(depth, self.DEPTH + 1)
        self.assertIsInstance(node, tree.Paragraph)
        self.assertEqual(len(node.lines), 2)

    def test_items(self):
        text = "- " * self.DEPTH + "one\n\n" + "  " * self.DEPTH + "two"
        depth, node = self._innermost(text)
        self.assertEqual(depth, 2 * self.DEPTH + 1)
        first = tree.Line(1, 2 * self.DEPTH + 1, "one")
        self.assertEqual(node.lines, (first,))


class AnyText(unittest.TestCase):
    """Seeded random text gives a document, well formed."""

    PIECES = (
        *("", " ", "  ", "    ", "\t", "\r", "\x00", "\xe9", "text"),
        *(">", "> ", "- ", "-", "* ", "+\t", "1. ", "1) ", "2.", "10. "),
        *("#", "## ", "===", "---", "***", "```", "~~~", "`"),
        *("<", "<div>", "<span>", "<!--", "-->", "[a]:", "/url", '"'),
    )

    def _assert_well_formed(self, node: tree.Node, message: str) -> None:
        places = [(child.line, child.column) for child in node.children]
        self.assertEqual(places, sorted(set(places)), message)
        for child in node.children:
            self._assert_child(node, child, message)

    def _assert_child(
        self, parent: tree.Node, child: tree.Node, message: str
    ) -> None:
        is_item = isinstance(child, tree.ListItem)
        self.assertEqual(is_item, isinstance(parent, tree.List), message)
        if isinstance(child, tree.List):
            first = child.children[0]
            self.assertEqual(
                (child.line, child.column), (first.line, first.column), message
            )

    def test_random_text_gives_a_well_formed_tree(self):
        source = random.Random(20261217)
        for _ in range(4000):
            text = "\n".join(
                "".join(source.choices(self.PIECES, k=source.randrange(6)))
                for _ in range(source.randrange(9))
            )
            waiting = [containers.parse(text)]
            while waiting:
                node = waiting.pop()
                self._assert_well_formed(node, repr(text))
                waiting += node.children
