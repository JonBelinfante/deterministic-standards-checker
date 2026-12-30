# python-kind: test
"""The walks of the rule bases and their depth (C-3)."""

import dataclasses
import unittest

from javacheck.rules import base
from javacheck.syntax import tree_decls, tree_stmts
from tests.test_base import (
    STATES,
    Calls,
    Members,
    Tokens,
    Types,
    Whole,
    source_of,
    with_unit,
)
from tests.test_syntax_tree import DEPTH, deep, leaf, make


class TheWalks(unittest.TestCase):
    def test_a_node_rule_sees_the_nodes_of_its_types_with_their_parents(self):
        found = Calls().check(source_of(STATES["parsed"]))
        shown = [item.detail for item in found.findings]
        self.assertEqual(
            shown,
            [
                "CompilationUnit,ClassDecl",
                "CompilationUnit,ClassDecl",
                "CompilationUnit,ClassDecl,MethodDecl,Block,LocalClassStateme"
                "nt,ClassDecl",
                "CompilationUnit,ClassDecl,ClassDecl",
            ],
        )

    def test_a_node_rule_with_no_node_of_its_types_is_not_applicable(self):
        data = b"// java-kind: library\nclass A { int x; }\n"
        self.assertEqual(Calls().check(source_of(data)), base.Outcome())

    def test_a_node_rule_with_no_types_judges_nothing(self):
        class Nothing(Calls):
            node_types = ()

        self.assertFalse(
            Nothing().check(source_of(STATES["parsed"])).applicable
        )

    def test_a_type_rule_sees_each_type_with_the_types_around_it(self):
        found = Types().check(source_of(STATES["parsed"]))
        self.assertEqual(
            [item.detail for item in found.findings], ["0", "1", "1"]
        )

    def test_a_local_type_has_the_class_around_it(self):
        found = Types().check(source_of(STATES["parsed"]))
        self.assertEqual(found.findings[1].line, 6)

    def test_a_type_rule_on_a_file_with_no_type_is_not_applicable(self):
        self.assertFalse(
            Types().check(source_of(b"// java-kind: library\n")).applicable
        )

    def test_a_member_rule_sees_methods_constructors_and_initialisers(self):
        found = Members().check(source_of(STATES["parsed"]))
        self.assertEqual(
            [item.detail for item in found.findings],
            [
                "ConstructorDecl1",
                "Initializer1",
                "MethodDecl1",
                "MethodDecl2",
                "MethodDecl2",
            ],
        )

    def test_a_field_is_not_a_member_for_the_member_rule(self):
        data = b"// java-kind: library\nclass A { int x; }\n"
        self.assertFalse(Members().check(source_of(data)).applicable)

    def test_a_compact_constructor_is_a_member(self):
        data = b"// java-kind: library\nrecord P(int a) { P { } }\n"
        found = Members().check(source_of(data))
        self.assertEqual(
            [item.detail for item in found.findings],
            ["CompactConstructorDecl1"],
        )

    def test_a_member_rule_sees_a_method_of_an_enum_and_an_interface(self):
        data = (
            b"// java-kind: library\nenum E { A; void f() { } }\n"
            b"interface I { void g(); }\n"
        )
        found = Members().check(source_of(data))
        self.assertEqual(len(found.findings), 2)

    def test_the_hook_outcome_of_each_node_is_combined(self):
        class Quiet(Calls):
            def check_node(self, node, parents, source):
                return base.Outcome()

        self.assertEqual(
            Quiet().check(source_of(STATES["parsed"])), base.Outcome()
        )

    def test_a_node_rule_hook_with_no_finding_is_applicable(self):
        class Clean(Calls):
            def check_node(self, node, parents, source):
                return base.report([])

        self.assertEqual(
            Clean().check(source_of(STATES["parsed"])), base.Outcome(True, ())
        )


class TheDepth(unittest.TestCase):
    def test_a_tree_10000_levels_deep_is_judged_by_every_base(self):
        source = with_unit(deep(DEPTH, leaf()))
        self.assertEqual(Whole().check(source).findings[0].detail, "the unit")
        self.assertEqual(Tokens().check(source).applicable, True)
        self.assertFalse(Calls().check(source).applicable)
        self.assertFalse(Types().check(source).applicable)
        self.assertFalse(Members().check(source).applicable)

    def test_a_node_rule_reaches_the_deepest_node(self):
        class Deepest(base.NodeRule):
            rule_id = "JAV-FAKE-007"
            node_types = (tree_stmts.EmptyStatement,)

            def check_node(self, node, parents, source):
                return base.report([base.Finding(1, 1, str(len(parents)))])

        found = Deepest().check(with_unit(deep(DEPTH, leaf())))
        self.assertEqual(
            [item.detail for item in found.findings], [str(DEPTH)]
        )

    def test_a_type_and_a_member_at_the_bottom_of_a_deep_tree_are_found(self):
        cls = dataclasses.replace(
            make(tree_decls.ClassDecl, False), members=()
        )
        method = make(tree_decls.MethodDecl, False)
        cls = dataclasses.replace(cls, members=(method,))
        source = with_unit(deep(DEPTH, cls))
        self.assertEqual(Types().check(source).findings[0].detail, "0")
        self.assertEqual(
            Members().check(source).findings[0].detail, "MethodDecl1"
        )

    def test_every_type_of_a_chain_of_nested_types_is_visited(self):
        built = dataclasses.replace(
            make(tree_decls.ClassDecl, False), members=()
        )
        for _ in range(300):
            built = dataclasses.replace(
                make(tree_decls.ClassDecl, False), members=(built,)
            )
        unit = make(tree_decls.CompilationUnit, False)
        unit = dataclasses.replace(unit, types=(built,))
        found = Types().check(with_unit(unit))
        self.assertEqual(len(found.findings), 301)
        self.assertEqual(found.findings[-1].detail, "300")
