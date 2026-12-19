# python-kind: test
"""The outline of a document (design 4.6).

Each row is a document built from tree nodes and the outline it has:
for each heading its level, its heading text, its line, its column and
the index of its parent.
"""

from typing import NamedTuple
import unittest

from markdowncheck import outline
from markdowncheck.syntax import tree

DEPTH = 10_000

type Outline = tuple[tuple[int, str, int, int, int | None], ...]


class Case(NamedTuple):
    """One row of the table: a document and the outline it has."""

    name: str
    document: tree.Document
    expected: Outline


def _heading(
    line: int, level: int, text: str, column: int = 1, form: str = tree.ATX
) -> tree.Heading:
    return tree.Heading(line, column, level, form, text)


def _doc(*blocks: tree.Node) -> tree.Document:
    return tree.Document(1, 1, children=blocks)


def _quote(line: int, *blocks: tree.Node) -> tree.BlockQuote:
    return tree.BlockQuote(line, 1, children=blocks)


def _list(line: int, *blocks: tree.Node) -> tree.List:
    item = tree.ListItem(line, 1, children=blocks)
    return tree.List(line, 1, "-", children=(item,))


def _levels(*levels: int) -> tree.Document:
    return _doc(*(
        _heading(line, level, "x") for line, level in enumerate(levels, 1)
    ))


def _parents(levels: tuple[int, ...], *parents: int | None) -> Outline:
    return tuple(
        (level, "x", line, 1, parent)
        for line, (level, parent) in enumerate(
            zip(levels, parents, strict=True), 1
        )
    )


def _chain(
    name: str, levels: tuple[int, ...], *parents: int | None
) -> Case:
    return Case(name, _levels(*levels), _parents(levels, *parents))


TABLE = (
    ("empty document", _doc(), ()),
    (
        "no headings",
        _doc(tree.Paragraph(1, 1), tree.ThematicBreak(3, 1)),
        (),
    ),
    _chain("one title", (1,), None),
    _chain("one level under another", (1, 2), None, 0),
    _chain("three levels", (1, 2, 3), None, 0, 1),
    _chain("siblings", (1, 2, 2, 2), None, 0, 0, 0),
    _chain("back one level", (1, 2, 3, 2), None, 0, 1, 0),
    _chain("back two levels", (1, 2, 3, 1), None, 0, 1, None),
    _chain("a skipped level", (1, 3), None, 0),
    _chain("shallower after a skip", (1, 4, 2), None, 0, 0),
    _chain("siblings after a skip", (1, 3, 3), None, 0, 0),
    _chain("first heading at level 3", (3,), None),
    _chain("level 2 before level 1", (2, 1), None, None),
    _chain("no parent is shared", (3, 3, 2), None, None, None),
    _chain("two titles", (1, 2, 1, 2), None, 0, None, 2),
    _chain("all six levels", (1, 2, 3, 4, 5, 6), None, 0, 1, 2, 3, 4),
    _chain("level 6 twice", (5, 6, 6), None, 0, 0),
    _chain("level 1 after level 6", (6, 1), None, None),
    _chain("every level upwards", (6, 5, 4, 3, 2, 1), *(None,) * 6),
    (
        "heading in a block quote",
        _doc(_heading(1, 1, "a"), _quote(3, _heading(3, 2, "b", 3))),
        ((1, "a", 1, 1, None), (2, "b", 3, 3, 0)),
    ),
    (
        "heading in a list item",
        _doc(_heading(1, 1, "a"), _list(3, _heading(3, 2, "b", 3))),
        ((1, "a", 1, 1, None), (2, "b", 3, 3, 0)),
    ),
    (
        "heading in a quote in a list item",
        _doc(_list(1, _quote(1, _heading(1, 2, "a", 5)))),
        ((2, "a", 1, 5, None),),
    ),
    (
        "a parent inside a container",
        _doc(_quote(1, _heading(1, 2, "a", 3)), _heading(3, 3, "b")),
        ((2, "a", 1, 3, None), (3, "b", 3, 1, 0)),
    ),
    (
        "order across containers",
        _doc(
            _quote(1, _heading(1, 1, "a", 3), _heading(2, 2, "b", 3)),
            _heading(4, 2, "c"),
            _list(6, _heading(6, 3, "d", 3)),
            _heading(8, 2, "e"),
        ),
        (
            (1, "a", 1, 3, None),
            (2, "b", 2, 3, 0),
            (2, "c", 4, 1, 0),
            (3, "d", 6, 3, 2),
            (2, "e", 8, 1, 0),
        ),
    ),
    (
        "both forms",
        _doc(_heading(1, 1, "a", form=tree.SETEXT), _heading(4, 2, "b")),
        ((1, "a", 1, 1, None), (2, "b", 4, 1, 0)),
    ),
    (
        "setext text of two lines",
        _doc(_heading(1, 2, "one\ntwo", form=tree.SETEXT)),
        ((2, "one\ntwo", 1, 1, None),),
    ),
    (
        "text is not normalised",
        _doc(_heading(1, 2, "Ins  *Tall*"), _heading(2, 2, "Été \\#")),
        ((2, "Ins  *Tall*", 1, 1, None), (2, "Été \\#", 2, 1, None)),
    ),
    ("empty heading text", _doc(_heading(1, 1, "")), ((1, "", 1, 1, None),)),
)


def _rows(document: tree.Document) -> Outline:
    return tuple(
        (
            entry.heading.level,
            entry.heading.text,
            entry.heading.line,
            entry.heading.column,
            entry.parent,
        )
        for entry in outline.outline(document)
    )


class TheOutline(unittest.TestCase):
    def test_each_document_has_its_outline(self):
        for name, document, expected in TABLE:
            with self.subTest(name=name):
                self.assertEqual(_rows(document), expected)

    def test_an_entry_holds_the_node_of_the_tree(self):
        heading = _heading(3, 2, "a", 3)
        (entry,) = outline.outline(_doc(_quote(3, heading)))
        self.assertIs(entry.heading, heading)

    def test_equal_headings_are_each_an_entry(self):
        first, second = _heading(1, 2, "a"), _heading(1, 2, "a")
        found = outline.outline(_doc(_quote(1, first), _quote(1, second)))
        self.assertEqual(len(found), 2)
        self.assertIs(found[0].heading, first)
        self.assertIs(found[1].heading, second)

    def test_a_heading_is_found_at_any_depth(self):
        heading = _heading(1, 1, "a")
        node: tree.Node = heading
        for _ in range(DEPTH):
            node = _quote(1, node)
        (entry,) = outline.outline(_doc(node))
        self.assertIs(entry.heading, heading)
