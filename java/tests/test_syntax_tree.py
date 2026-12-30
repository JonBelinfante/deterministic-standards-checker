# python-kind: test
"""The tree: every node kind is built, immutable, compared flat."""

import dataclasses
import inspect
import itertools
from operator import attrgetter
import types
import typing
import unittest

from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

DEPTH = 10_000
NODE_MODULES = (tree_base, tree_decls, tree_exprs, tree_stmts, tree_types)


def kinds_of(module):
    """List the node kinds a module defines, apart from the base node.

    Args:
        module: One of the modules that hold the nodes.

    Returns:
        The classes defined in the module itself, not those it imports.
    """
    members = inspect.getmembers(module, inspect.isclass)
    return [
        kind
        for _, kind in members
        if kind.__module__ == module.__name__ and kind is not tree_base.Node
    ]


KINDS = sorted(
    itertools.chain.from_iterable(map(kinds_of, NODE_MODULES)),
    key=lambda kind: kind.__name__,
)


def leaf(first=0):
    """Build an empty statement that starts and ends at one token.

    Args:
        first: The index of the token.

    Returns:
        A node with no children, to stand where a test needs a child.
    """
    return tree_stmts.EmptyStatement(first, first)


def value_for(hint, full):
    """A value of a type hint: the smallest, or one with each part.

    Args:
        hint: The type hint of a field.
        full: True for a value with each part, False for the smallest.

    Returns:
        A value that fits the hint.
    """
    args = typing.get_args(hint)
    if type(None) in args and isinstance(hint, types.UnionType):
        if not full:
            return None
        hint = next(arg for arg in args if arg is not type(None))
        args = typing.get_args(hint)
    if isinstance(hint, types.UnionType):
        hint = args[0]
    return plain_value(hint, args, full)


def plain_value(hint, args, full):
    """A value of a hint that is not an optional or a union.

    Args:
        hint: The type hint of a field.
        args: The arguments of the hint, or of the union it came from.
        full: True for a value with each part, False for the smallest.

    Returns:
        A tuple, a number, a string or a node of the hinted kind.
    """
    scalars = {bool: full, int: 5 if full else 4, str: "x"}
    if typing.get_origin(hint) is tuple:
        return (value_for(args[0], full),) if full else ()
    if hint in scalars:
        return scalars[hint]
    return leaf() if hint is tree_base.Node else make(hint, full)


def make(kind, full):
    """Build a node of a kind, with each field set or the smallest.

    Args:
        kind: The node class.
        full: True for a node with each part, False for the smallest.

    Returns:
        A node that spans tokens 1 to 3.
    """
    hints = typing.get_type_hints(kind)
    given = {
        field.name: value_for(hints[field.name], full)
        for field in dataclasses.fields(kind)
        if field.name not in ("first", "last")
    }
    return kind(1, 3, **given)


class TheKinds(unittest.TestCase):
    def test_there_are_kinds_of_every_family(self):
        names = {kind.__name__ for kind in KINDS}
        for name in (
            "CompilationUnit",
            "ClassDecl",
            "IfChain",
            "AdditiveChain",
            "MemberChain",
            "Annotation",
            "ClassType",
            "TypePattern",
            "CommentRef",
            "Block",
        ):
            self.assertIn(name, names)

    def test_every_kind_is_a_node_and_a_frozen_data_class(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                self.assertTrue(issubclass(kind, tree_base.Node))
                self.assertTrue(dataclasses.is_dataclass(kind))
                self.assertTrue(kind.__dataclass_params__.frozen)

    def test_every_kind_has_first_and_last_before_its_own_fields(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                names = [field.name for field in dataclasses.fields(kind)]
                self.assertEqual(names[:2], ["first", "last"])

    def test_every_kind_is_built_bare_and_full(self):
        for kind in KINDS:
            for full in (False, True):
                with self.subTest(kind=kind.__name__, full=full):
                    built = make(kind, full)
                    self.assertIsInstance(built, kind)
                    self.assertEqual((built.first, built.last), (1, 3))

    def test_every_kind_is_immutable(self):
        for kind in KINDS:
            built = make(kind, True)
            for field in dataclasses.fields(kind):
                with (
                    self.subTest(kind=kind.__name__, field=field.name),
                    self.assertRaises(dataclasses.FrozenInstanceError),
                ):
                    built.__setattr__(field.name, None)
            with self.subTest(kind=kind.__name__, extra=True):
                with self.assertRaises(dataclasses.FrozenInstanceError):
                    built.more = 1
                with self.assertRaises(dataclasses.FrozenInstanceError):
                    del built.first

    def test_a_kind_is_equal_to_its_copy_and_not_to_another_kind(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                self.assertEqual(make(kind, True), make(kind, True))
                self.assertEqual(
                    hash(make(kind, True)), hash(make(kind, True))
                )
                self.assertNotEqual(
                    make(kind, True),
                    (
                        leaf(1)
                        if kind is not tree_stmts.EmptyStatement
                        else tree_base.Node(1, 3)
                    ),
                )

    def test_a_change_in_any_field_makes_trees_unequal(self):
        for kind in KINDS:
            base = make(kind, True)
            for field in dataclasses.fields(kind):
                with self.subTest(kind=kind.__name__, field=field.name):
                    new = (
                        0
                        if field.name == "first"
                        else change(attrgetter(field.name)(base))
                    )
                    other = dataclasses.replace(base, **{field.name: new})
                    self.assertNotEqual(base, other)

    def test_the_children_of_every_kind_are_nodes_in_field_order(self):
        for kind in KINDS:
            with self.subTest(kind=kind.__name__):
                built = make(kind, True)
                found = tree_base.child_nodes(built)
                self.assertTrue(
                    all(isinstance(child, tree_base.Node) for child in found)
                )

    def test_the_children_come_in_the_order_of_the_fields(self):
        chain = tree_stmts.IfChain(
            0, 9, (tree_stmts.IfBranch(0, 4, leaf(1), leaf(2)),), leaf(3)
        )
        self.assertEqual(
            tree_base.child_nodes(chain), (chain.branches[0], leaf(3))
        )
        self.assertEqual(
            tree_base.child_nodes(chain.branches[0]), (leaf(1), leaf(2))
        )
        self.assertEqual(
            tree_base.child_nodes(tree_exprs.Literal(1, 1, "int")), ()
        )

    def test_the_text_of_a_node_is_short_and_has_no_child(self):
        shown = repr(
            tree_exprs.Parenthesized(2, 9, tree_exprs.Literal(3, 3, "int"))
        )
        self.assertEqual(shown, "Parenthesized(first=2, last=9)")
        self.assertEqual(
            repr(tree_exprs.Literal(3, 3, "int")),
            "Literal(first=3, last=3, kind='int')",
        )

    def test_a_node_does_not_equal_what_is_not_a_node(self):
        self.assertNotEqual(leaf(), 0)
        self.assertNotEqual(leaf(), ())


CHANGES = (
    (bool, lambda value: not value),
    (int, lambda value: value + 7),
    (str, lambda value: value + "y"),
    (tuple, lambda value: value + (leaf(9),)),
)


def change(value):
    """Give another value of the same kind of field.

    Args:
        value: The value of a field.

    Returns:
        A value that differs from it and fits the same field.
    """
    for kind, alter in CHANGES:
        if isinstance(value, kind):
            return alter(value)
    if isinstance(value, tree_stmts.EmptyStatement):
        return tree_stmts.Block(1, 3, ())
    return leaf(9)


class TheSpan(unittest.TestCase):
    def test_a_node_spans_tokens_in_order(self):
        self.assertEqual(tree_stmts.Block(2, 2, ()).last, 2)

    def test_a_negative_first_is_refused(self):
        with self.assertRaises(ValueError):
            tree_stmts.Block(-1, 2, ())

    def test_a_last_before_the_first_is_refused(self):
        with self.assertRaises(ValueError):
            tree_stmts.Block(3, 2, ())

    def test_only_an_empty_unit_ends_before_it_starts(self):
        unit = tree_decls.CompilationUnit(0, -1, None, (), (), ())
        self.assertEqual(unit.last, -1)
        with self.assertRaises(ValueError):
            tree_decls.CompilationUnit(0, -2, None, (), (), ())
        with self.assertRaises(ValueError):
            tree_stmts.Block(0, -1, ())


class TheShapes(unittest.TestCase):
    def test_an_if_with_else_ifs_is_one_node(self):
        branches = tuple(
            tree_stmts.IfBranch(index, index + 1, leaf(index), leaf(index + 1))
            for index in range(0, 5000, 2)
        )
        chain = tree_stmts.IfChain(0, 5001, branches, leaf(5001))
        self.assertEqual(len(chain.branches), 2500)
        self.assertEqual(len(tree_base.child_nodes(chain)), 2501)

    def test_each_level_has_its_own_chain_kind(self):
        levels = (
            tree_exprs.MultiplicativeChain,
            tree_exprs.AdditiveChain,
            tree_exprs.ShiftChain,
            tree_exprs.RelationalChain,
            tree_exprs.EqualityChain,
            tree_exprs.BitAndChain,
            tree_exprs.BitXorChain,
            tree_exprs.BitOrChain,
            tree_exprs.AndChain,
            tree_exprs.OrChain,
        )
        self.assertEqual(len({level for level in levels}), 10)
        for level in levels:
            self.assertTrue(issubclass(level, tree_exprs.BinaryChain))
            self.assertNotEqual(
                level(0, 2, (leaf(0), leaf(2)), (1,)),
                (
                    tree_exprs.AdditiveChain(0, 2, (leaf(0), leaf(2)), (1,))
                    if level is not tree_exprs.AdditiveChain
                    else tree_exprs.OrChain(0, 2, (leaf(0), leaf(2)), (1,))
                ),
            )

    def test_a_long_concatenation_is_flat(self):
        count = 10_000
        chain = tree_exprs.AdditiveChain(
            0,
            2 * count,
            tuple(leaf(2 * index) for index in range(count + 1)),
            tuple(range(1, 2 * count, 2)),
        )
        self.assertEqual(len(tree_base.child_nodes(chain)), count + 1)

    def test_a_long_member_chain_is_flat(self):
        links = tuple(
            tree_exprs.FieldLink(index, index, index)
            for index in range(1, DEPTH)
        )
        chain = tree_exprs.MemberChain(0, DEPTH, leaf(), links)
        self.assertEqual(len(tree_base.child_nodes(chain)), DEPTH)
        self.assertEqual(
            chain, tree_exprs.MemberChain(0, DEPTH, leaf(), links)
        )


def deep(depth, bottom):
    """Wrap a node in parentheses, many levels deep.

    Args:
        depth: The number of levels.
        bottom: The node at the bottom.

    Returns:
        The outermost node.
    """
    built = bottom
    for level in range(depth):
        built = tree_exprs.Parenthesized(0, 100 + level, built)
    return built


def deep_block(extra):
    """A block of a deep tree followed by more nodes.

    Args:
        extra: A tuple of nodes after the deep one.

    Returns:
        The block.
    """
    return tree_stmts.Block(0, 9, (deep(DEPTH, leaf()),) + extra)


class TheDepth(unittest.TestCase):
    def test_two_trees_10000_levels_deep_compare_equal(self):
        self.assertEqual(deep(DEPTH, leaf()), deep(DEPTH, leaf()))

    def test_they_differ_at_the_deepest_level(self):
        self.assertNotEqual(deep(DEPTH, leaf(0)), deep(DEPTH, leaf(1)))

    def test_they_differ_in_a_tuple_at_the_top_of_a_deep_tree(self):
        self.assertEqual(deep_block(()), deep_block(()))
        self.assertNotEqual(deep_block(()), deep_block((leaf(),)))

    def test_a_different_depth_is_unequal(self):
        self.assertNotEqual(deep(DEPTH, leaf()), deep(DEPTH + 1, leaf()))

    def test_the_text_and_the_hash_of_a_deep_tree_are_short(self):
        built = deep(DEPTH, leaf())
        self.assertLess(len(repr(built)), 100)
        self.assertIsInstance(hash(built), int)

    def test_the_children_of_a_deep_tree_are_one_node(self):
        self.assertEqual(len(tree_base.child_nodes(deep(DEPTH, leaf()))), 1)

    def test_the_same_tree_is_equal_to_itself_at_once(self):
        built = deep(DEPTH, leaf())
        self.assertEqual(built, built)
