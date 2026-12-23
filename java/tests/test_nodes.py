# python-kind: test
"""The nodes below a node and their parents, for every kind and at depth."""

import unittest

from javacheck import nodes
from javacheck.syntax import tree
from javacheck.syntax.tree import Node

from tests.test_syntax_tree import DEPTH, KINDS, deep, leaf, make


def spans(root):
    return [(found.first, found.last) for found in nodes.below(root)]


class TheOrder(unittest.TestCase):
    def test_a_node_with_nothing_below_it_has_nothing(self):
        self.assertEqual(list(nodes.below(leaf())), [])
        self.assertEqual(list(nodes.walk(leaf())), [])

    def test_the_nodes_are_in_document_order_and_the_root_is_left_out(self):
        first = tree.Block(1, 4, (leaf(2), leaf(3)))
        second = tree.Block(5, 8, (leaf(6),))
        root = tree.Block(0, 9, (first, second))
        self.assertEqual(spans(root), [(1, 4), (2, 2), (3, 3), (5, 8), (6, 6)])

    def test_a_tuple_field_and_a_plain_field_keep_the_order_of_the_fields(self):
        parenthesized = tree.Parenthesized(1, 3, leaf(2))
        root = tree.Block(0, 5, (leaf(0), parenthesized, leaf(4)))
        self.assertEqual(spans(root), [(0, 0), (1, 3), (2, 2), (4, 4)])


class TheParents(unittest.TestCase):
    def test_the_parents_run_from_the_root_to_the_direct_parent(self):
        inner = leaf(2)
        middle = tree.Parenthesized(1, 3, inner)
        root = tree.Block(0, 4, (middle, leaf(4)))
        found = [(item, parents) for item, parents in nodes.walk(root)]
        self.assertEqual([item for item, _ in found], [middle, inner, leaf(4)])
        self.assertEqual(found[0][1], (root,))
        self.assertEqual(found[1][1], (root, middle))
        self.assertEqual(found[2][1], (root,))

    def test_below_gives_the_nodes_of_walk(self):
        root = tree.Block(0, 4, (tree.Parenthesized(1, 3, leaf(2)),))
        self.assertEqual(list(nodes.below(root)), [item for item, _ in nodes.walk(root)])

    def test_the_parents_are_the_objects_of_the_tree(self):
        inner = leaf(2)
        root = tree.Block(0, 4, (tree.Parenthesized(1, 3, inner),))
        _, parents = list(nodes.walk(root))[1]
        self.assertIs(parents[0], root)


class TheKinds(unittest.TestCase):
    def test_every_kind_is_walked_bare_and_full(self):
        for kind in KINDS:
            for full in (False, True):
                with self.subTest(kind=kind.__name__, full=full):
                    built = make(kind, full)
                    found = list(nodes.walk(built))
                    for item, parents in found:
                        self.assertIsInstance(item, Node)
                        self.assertIs(parents[0], built)
                    self.assertEqual(
                        [item for item, _ in found if len(item_parents(found, item)) == 1],
                        list(tree.child_nodes(built)),
                    )

    def test_a_full_node_of_each_kind_has_the_nodes_it_holds_below_it(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                built = make(kind, True)
                self.assertGreaterEqual(
                    len(list(nodes.below(built))), len(tree.child_nodes(built)),
                )


def item_parents(found, item):
    return next(parents for other, parents in found if other is item)


class TheDepth(unittest.TestCase):
    def test_a_tree_10000_levels_deep_is_walked_without_recursion(self):
        root = deep(DEPTH, leaf())
        count = 0
        for count, (_, parents) in enumerate(nodes.walk(root), 1):
            if count == DEPTH:
                self.assertEqual(len(parents), DEPTH)
        self.assertEqual(count, DEPTH)

    def test_below_a_deep_tree_ends_with_its_deepest_node(self):
        self.assertEqual(list(nodes.below(deep(DEPTH, leaf(7))))[-1], leaf(7))

    def test_a_wide_tree_is_walked(self):
        root = tree.Block(0, DEPTH, tuple(leaf(i) for i in range(DEPTH)))
        self.assertEqual(len(list(nodes.below(root))), DEPTH)
