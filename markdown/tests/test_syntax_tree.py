# python-kind: test
"""The nodes of the syntax tree (design 4.10).

Every kind of node is built here, with its fields and its position. The
comparison of nodes is tested at a depth that recursion could not reach
(Markdown decision 010).
"""

import dataclasses
import unittest

from markdowncheck.syntax import tree

DEPTH = 10_000
LINES = (tree.Line(3, 5, "one"), tree.Line(4, 3, "two"))
TEXT = tree.Text(3, 5, "one")

NODES = (
    tree.Node(9, 8),
    tree.Document(1, 1, children=(tree.ThematicBreak(1, 1),)),
    tree.Heading(2, 3, 1, tree.ATX, "one", children=(TEXT,)),
    tree.Heading(3, 5, 2, tree.SETEXT, "one\ntwo", LINES),
    tree.ThematicBreak(5, 2),
    tree.CodeBlock(2, 3, tree.FENCED, "`", "python", LINES),
    tree.CodeBlock(2, 3, tree.FENCED, "~"),
    tree.CodeBlock(3, 5, tree.INDENTED, lines=LINES),
    tree.HtmlBlock(3, 5, LINES),
    tree.LinkDefinition(6, 1, "Label"),
    tree.Paragraph(3, 5, LINES, children=(TEXT,)),
    tree.BlockQuote(7, 1, children=(tree.ThematicBreak(7, 3),)),
    tree.List(8, 1, "-", children=(tree.ListItem(8, 1),)),
    tree.List(8, 1, "", 3, children=(tree.ListItem(8, 1),)),
    tree.ListItem(8, 4, children=(tree.ThematicBreak(8, 6),)),
    TEXT,
    tree.CodeSpan(4, 7, "``a ` b``"),
    tree.Autolink(4, 9, "<https://example.com>"),
    tree.HtmlInline(4, 2, "<!-- a\nb -->"),
    tree.Link(5, 6, tree.INLINE, children=(TEXT,)),
    tree.Link(5, 6, tree.REFERENCE),
    tree.Image(5, 8, tree.INLINE, "one", children=(TEXT,)),
    tree.Image(5, 8, tree.REFERENCE, ""),
)


def _sample() -> tree.Document:
    text = tree.Text(1, 8, "site")
    link = tree.Link(1, 7, tree.INLINE, children=(text,))
    paragraph = tree.Paragraph(
        1, 5, (tree.Line(1, 5, "a [site](x)"),), children=(link,)
    )
    item = tree.ListItem(1, 3, children=(paragraph,))
    items = tree.List(1, 3, "-", children=(item,))
    quote = tree.BlockQuote(1, 1, children=(items,))
    return tree.Document(1, 1, children=(quote,))


def _nested(kind: type[tree.Node], innermost: tree.Node) -> tree.Node:
    node = innermost
    for _ in range(DEPTH):
        node = kind(1, 1, children=(node,))
    return node


class EveryKind(unittest.TestCase):
    def test_every_kind_of_node_is_built(self):
        kinds = {
            value
            for value in tree.__dict__.values()
            if dataclasses.is_dataclass(value)
        }
        self.assertEqual(kinds - {tree.Line}, {type(node) for node in NODES})

    def test_every_data_class_of_the_module_is_exported(self):
        classes = {
            name
            for name, value in tree.__dict__.items()
            if dataclasses.is_dataclass(value)
        }
        self.assertLessEqual(classes, set(tree.__all__))

    def test_the_kinds_of_design_4_10_are_nodes(self):
        names = {type(node).__name__ for node in NODES} - {"Node"}
        self.assertEqual(
            names,
            {
                "Document",
                "Heading",
                "ThematicBreak",
                "CodeBlock",
                "HtmlBlock",
                "LinkDefinition",
                "Paragraph",
                "BlockQuote",
                "List",
                "ListItem",
                "Text",
                "CodeSpan",
                "Autolink",
                "HtmlInline",
                "Link",
                "Image",
            },
        )

    def test_every_node_starts_with_its_line_and_column(self):
        for node in NODES:
            with self.subTest(node=node):
                names = [each.name for each in dataclasses.fields(node)]
                self.assertEqual(names[:2], ["line", "column"])

    def test_children_are_a_tuple_of_nodes(self):
        for node in NODES:
            with self.subTest(node=node):
                self.assertIs(type(node.children), tuple)
                for child in node.children:
                    self.assertIsInstance(child, tree.Node)

    def test_no_field_of_a_node_can_be_changed(self):
        for node in NODES:
            for each in dataclasses.fields(node):
                self._assert_fixed(node, each.name)

    def _assert_fixed(self, node: tree.Node, name: str) -> None:
        with (
            self.subTest(node=node, field=name),
            self.assertRaises(dataclasses.FrozenInstanceError),
        ):
            node.__setattr__(name, None)


class TheFields(unittest.TestCase):
    def test_a_line(self):
        line = tree.Line(4, 3, "\ttwo")
        self.assertEqual((line.line, line.column, line.text), (4, 3, "\ttwo"))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            line.text = "other"

    def test_an_atx_heading(self):
        node = tree.Heading(2, 3, 1, tree.ATX, "one", children=(TEXT,))
        self.assertEqual((node.line, node.column, node.level), (2, 3, 1))
        self.assertEqual(
            (node.form, node.text, node.lines), ("atx", "one", ())
        )
        self.assertEqual(node.children, (TEXT,))

    def test_a_setext_heading(self):
        node = tree.Heading(3, 5, 2, tree.SETEXT, "one\ntwo", LINES)
        self.assertEqual((node.form, node.lines), ("setext", LINES))

    def test_a_fenced_code_block(self):
        node = tree.CodeBlock(2, 3, tree.FENCED, "`", "python", LINES)
        self.assertEqual(
            (node.form, node.fence, node.info, node.lines),
            ("fenced", "`", "python", LINES),
        )

    def test_an_indented_code_block(self):
        node = tree.CodeBlock(3, 5, tree.INDENTED, lines=LINES)
        self.assertEqual(
            (node.form, node.fence, node.info), ("indented", "", "")
        )

    def test_an_html_block(self):
        self.assertEqual(tree.HtmlBlock(3, 5, LINES).lines, LINES)

    def test_a_link_definition(self):
        self.assertEqual(tree.LinkDefinition(6, 1, "Label").label, "Label")

    def test_a_paragraph(self):
        node = tree.Paragraph(3, 5, LINES, children=(TEXT,))
        self.assertEqual((node.lines, node.children), (LINES, (TEXT,)))

    def test_a_bullet_list(self):
        node = tree.List(8, 1, "*")
        self.assertEqual((node.bullet, node.start), ("*", None))

    def test_an_ordered_list(self):
        node = tree.List(8, 1, "", 0)
        self.assertEqual((node.bullet, node.start), ("", 0))

    def test_the_inlines_that_hold_their_text(self):
        for kind in (tree.Text, tree.CodeSpan, tree.Autolink, tree.HtmlInline):
            with self.subTest(kind=kind.__name__):
                node = kind(4, 7, "as written")
                self.assertEqual(
                    (node.line, node.column, node.text), (4, 7, "as written")
                )

    def test_a_link(self):
        node = tree.Link(5, 6, tree.REFERENCE, children=(TEXT,))
        self.assertEqual((node.form, node.children), ("reference", (TEXT,)))

    def test_an_image(self):
        node = tree.Image(5, 8, tree.INLINE, "  ")
        self.assertEqual((node.form, node.alt), ("inline", "  "))

    def test_an_image_whose_text_is_part_of_a_longer_string(self):
        source = "see ![a cat](c) now"
        node = tree.Image(5, 8, tree.INLINE, source, start=6, end=11)
        self.assertEqual(node.alt, "a cat")


class Comparison(unittest.TestCase):
    def test_two_trees_built_alike_are_equal_and_hash_alike(self):
        self.assertEqual(_sample(), _sample())
        self.assertEqual(hash(_sample()), hash(_sample()))

    def test_a_different_position_is_a_different_node(self):
        self.assertNotEqual(tree.Text(1, 1, "a"), tree.Text(2, 1, "a"))
        self.assertNotEqual(tree.Text(1, 1, "a"), tree.Text(1, 2, "a"))

    def test_a_different_field_is_a_different_node(self):
        self.assertNotEqual(tree.Text(1, 1, "a"), tree.Text(1, 1, "b"))

    def test_images_are_compared_by_their_alternative_text(self):
        alone = tree.Image(1, 1, tree.INLINE, "a")
        inside = tree.Image(1, 1, tree.INLINE, "xay", start=1, end=2)
        other = tree.Image(1, 1, tree.INLINE, "xby", start=1, end=2)
        self.assertEqual(alone, inside)
        self.assertNotEqual(inside, other)

    def test_a_different_kind_is_a_different_node(self):
        self.assertNotEqual(tree.Text(1, 1, "a"), tree.CodeSpan(1, 1, "a"))

    def test_a_different_number_of_children_is_a_different_node(self):
        one = tree.ListItem(1, 1, children=(tree.ThematicBreak(1, 3),))
        self.assertNotEqual(one, tree.ListItem(1, 1))

    def test_a_different_child_is_a_different_node(self):
        one = tree.ListItem(1, 1, children=(tree.ThematicBreak(1, 3),))
        two = tree.ListItem(1, 1, children=(tree.ThematicBreak(1, 4),))
        self.assertNotEqual(one, two)

    def test_the_order_of_the_children_counts(self):
        first, second = tree.Text(1, 1, "a"), tree.Text(1, 2, "b")
        self.assertNotEqual(
            tree.Paragraph(1, 1, children=(first, second)),
            tree.Paragraph(1, 1, children=(second, first)),
        )

    def test_a_node_is_not_equal_to_something_else(self):
        self.assertNotEqual(tree.Text(1, 1, "a"), "a")

    def test_a_node_is_replaced_with_new_children(self):
        bare = tree.Paragraph(3, 5, LINES)
        filled = dataclasses.replace(bare, children=(TEXT,))
        self.assertEqual(filled, tree.Paragraph(3, 5, LINES, children=(TEXT,)))
        self.assertEqual(bare.children, ())


class DeepTrees(unittest.TestCase):
    def test_deep_block_quotes_are_compared_and_hashed(self):
        leaf = tree.ThematicBreak(1, 1)
        one = _nested(tree.BlockQuote, leaf)
        two = _nested(tree.BlockQuote, leaf)
        self.assertTrue(one == two)
        self.assertEqual(hash(one), hash(two))

    def test_a_difference_at_the_bottom_is_found(self):
        one = _nested(tree.ListItem, tree.ThematicBreak(1, 1))
        two = _nested(tree.ListItem, tree.ThematicBreak(1, 2))
        self.assertFalse(one == two)

    def test_the_repr_of_a_deep_tree_leaves_the_children_out(self):
        deep = _nested(tree.BlockQuote, tree.ThematicBreak(1, 1))
        self.assertEqual(repr(deep), "BlockQuote(line=1, column=1)")
    def test_no_kind_of_node_has_a_generated_method(self):
        base = tree.Node
        for kind in {type(node) for node in NODES}:
            with self.subTest(kind=kind.__name__):
                self.assertEqual(
                    (kind.__eq__, kind.__hash__, kind.__repr__),
                    (base.__eq__, base.__hash__, base.__repr__),
                )
