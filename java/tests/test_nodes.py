# python-kind: test
"""The nodes below a node and their parents, at any depth."""

import unittest

from javacheck import nodes
from javacheck.syntax import tree_base, tree_exprs, tree_stmts
from javacheck.syntax.tree_base import Node
from tests.test_syntax_tree import DEPTH, KINDS, deep, leaf, make


def spans(root):
    """List the first and last token of each node below a root.

    Args:
        root: The node to start from.

    Returns:
        The spans, in document order.
    """
    return [(found.first, found.last) for found in nodes.below(root)]


class TheOrder(unittest.TestCase):
    def test_a_node_with_nothing_below_it_has_nothing(self):
        self.assertEqual(list(nodes.below(leaf())), [])
        self.assertEqual(list(nodes.walk(leaf())), [])

    def test_the_nodes_are_in_document_order_and_the_root_is_left_out(self):
        first = tree_stmts.Block(1, 4, (leaf(2), leaf(3)))
        second = tree_stmts.Block(5, 8, (leaf(6),))
        root = tree_stmts.Block(0, 9, (first, second))
        self.assertEqual(spans(root), [(1, 4), (2, 2), (3, 3), (5, 8), (6, 6)])

    def test_a_tuple_field_and_a_plain_field_keep_the_order_of_the_fields(
        self,
    ):
        parenthesized = tree_exprs.Parenthesized(1, 3, leaf(2))
        root = tree_stmts.Block(0, 5, (leaf(0), parenthesized, leaf(4)))
        self.assertEqual(spans(root), [(0, 0), (1, 3), (2, 2), (4, 4)])


class TheParents(unittest.TestCase):
    def test_the_parents_run_from_the_root_to_the_direct_parent(self):
        inner = leaf(2)
        middle = tree_exprs.Parenthesized(1, 3, inner)
        root = tree_stmts.Block(0, 4, (middle, leaf(4)))
        found = [(item, parents) for item, parents in nodes.walk(root)]
        self.assertEqual([item for item, _ in found], [middle, inner, leaf(4)])
        self.assertEqual(found[0][1], (root,))
        self.assertEqual(found[1][1], (root, middle))
        self.assertEqual(found[2][1], (root,))

    def test_below_gives_the_nodes_of_walk(self):
        root = tree_stmts.Block(
            0, 4, (tree_exprs.Parenthesized(1, 3, leaf(2)),)
        )
        self.assertEqual(
            list(nodes.below(root)), [item for item, _ in nodes.walk(root)]
        )

    def test_the_parents_are_the_objects_of_the_tree(self):
        inner = leaf(2)
        root = tree_stmts.Block(0, 4, (tree_exprs.Parenthesized(1, 3, inner),))
        _, parents = list(nodes.walk(root))[1]
        self.assertIs(parents[0], root)


class TheKinds(unittest.TestCase):
    def _check_walk(self, kind, full):
        built = make(kind, full)
        found = list(nodes.walk(built))
        for item, parents in found:
            self.assertIsInstance(item, Node)
            self.assertIs(parents[0], built)
        self.assertEqual(
            [item for item, _ in found if len(item_parents(found, item)) == 1],
            list(tree_base.child_nodes(built)),
        )

    def test_every_kind_is_walked_bare_and_full(self):
        for kind in KINDS:
            for full in (False, True):
                with self.subTest(kind=kind.__name__, full=full):
                    self._check_walk(kind, full)

    def test_a_full_node_of_each_kind_has_the_nodes_it_holds_below_it(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                built = make(kind, True)
                self.assertGreaterEqual(
                    len(list(nodes.below(built))),
                    len(tree_base.child_nodes(built)),
                )


def item_parents(found, item):
    """Find the parents given for an item in a walk.

    Args:
        found: The nodes found.
        item: The node looked for.

    Returns:
        The parents of the item.
    """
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
        root = tree_stmts.Block(
            0, DEPTH, tuple(leaf(index) for index in range(DEPTH))
        )
        self.assertEqual(len(list(nodes.below(root))), DEPTH)


def reference(root, parents=()):
    """Walk a tree by recursion, to check the iterative walk.

    Args:
        root: The node to start from.
        parents: The parents already above the root.

    Returns:
        Each node below the root with its parents.
    """
    found = []
    for child in tree_base.child_nodes(root):
        found.append((child, (*parents, root)))
        found += reference(child, (*parents, root))
    return found


def mixed():
    """Build a tree that goes down, comes back up and goes down again.

    Returns:
        The root of the tree.
    """
    first = tree_exprs.Parenthesized(
        1, 3, tree_exprs.Parenthesized(2, 2, leaf(2))
    )
    second = tree_stmts.Block(
        4, 9, (leaf(5), tree_exprs.Parenthesized(6, 8, leaf(7)))
    )
    third = tree_stmts.Block(10, 14, (tree_stmts.Block(11, 13, (leaf(12),)),))
    return tree_stmts.Block(0, 15, (first, second, leaf(9), third, leaf(14)))


def _same_parents(test, found, wanted):
    """Check that a walk gives the nodes and parents wanted.

    Args:
        test: The test case that reports the failure.
        found: The nodes found.
        wanted: The wanted.
    """
    test.assertEqual(len(found), len(wanted))
    for (item, parents), (other, above) in zip(found, wanted, strict=True):
        test.assertIs(item, other)
        test.assertEqual(len(parents), len(above))
        for left, right in zip(parents, above, strict=True):
            test.assertIs(left, right)


class TheSharedWalk(unittest.TestCase):
    """A tree is walked once and every question is answered from it."""

    def test_walk_gives_what_plain_recursion_gives(self):
        built = mixed()
        _same_parents(self, list(nodes.walk(built)), reference(built))

    def test_the_walk_of_a_node_inside_a_tree_has_parents_from_that_node(self):
        built = mixed()
        list(nodes.walk(built))
        for inner, _ in reference(built):
            with self.subTest(inner=repr(inner)):
                _same_parents(self, list(nodes.walk(inner)), reference(inner))
                self.assertEqual(
                    len(list(nodes.below(inner))), len(reference(inner))
                )

    def test_matching_is_the_walk_kept_to_the_kinds(self):
        built = mixed()
        for kinds in (
            (tree_exprs.Parenthesized,),
            (tree_stmts.Block,),
            (tree_base.Node,),
            (tree_stmts.Block, tree_stmts.EmptyStatement),
            (),
        ):
            with self.subTest(kinds=[kind.__name__ for kind in kinds]):
                wanted = [
                    pair
                    for pair in reference(built)
                    if isinstance(pair[0], kinds)
                ]
                _same_parents(self, list(nodes.matching(built, kinds)), wanted)

    def test_matching_below_a_node_inside_a_tree_stays_inside_it(self):
        built = mixed()
        list(nodes.walk(built))
        inner = tree_base.child_nodes(built)[3]
        wanted = [
            pair
            for pair in reference(inner)
            if isinstance(pair[0], tree_stmts.EmptyStatement)
        ]
        _same_parents(
            self,
            list(nodes.matching(inner, (tree_stmts.EmptyStatement,))),
            wanted,
        )

    def test_matching_in_a_deep_tree_keeps_every_parent(self):
        root = deep(DEPTH, leaf())
        found = list(nodes.matching(root, (tree_stmts.EmptyStatement,)))
        self.assertEqual(len(found), 1)
        self.assertEqual(len(found[0][1]), DEPTH)

    def test_a_tree_is_walked_once_whatever_is_asked_of_it(self):
        built = mixed()
        walks = []
        original = nodes._Order.__init__

        def counted(order, root):
            walks.append(root)
            original(order, root)

        nodes._Order.__init__ = counted
        try:
            list(nodes.walk(built))
            list(nodes.below(built))
            list(nodes.matching(built, (tree_stmts.Block,)))
            for inner, _ in reference(built):
                list(nodes.walk(inner))
                list(nodes.below(inner))
                list(nodes.matching(inner, (tree_stmts.Block,)))
        finally:
            nodes._Order.__init__ = original
        self.assertEqual(walks, [built])

    def test_the_tree_is_not_changed_by_a_walk(self):
        built = mixed()
        before = [
            (type(item), item.first, item.last) for item, _ in reference(built)
        ]
        list(nodes.walk(built))
        self.assertEqual(built, mixed())
        self.assertEqual(
            before,
            [
                (type(item), item.first, item.last)
                for item, _ in reference(built)
            ],
        )
