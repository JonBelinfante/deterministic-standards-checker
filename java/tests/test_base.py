# python-kind: test
"""The rule bases: guards, walks, helpers and depth (C-3)."""

import dataclasses
import unittest

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import parse, tree
from tests.test_syntax_tree import DEPTH, deep, leaf, make

BODY = (
    "class A {\n"
    "    int x;\n"
    "    A() { }\n"
    "    static { }\n"
    "    void f() { class L { void g() { } } }\n"
    "    class B { void h() { } }\n"
    "}\n"
)
STATES = {
    "parsed": b"// java-kind: library\n" + BODY.encode("utf-8"),
    "newer": b"// java-kind: library\nclass A { void f() { int _ = 1; } }\n",
    "not-parsed": b"// java-kind: library\nclass A {\n",
    "not-utf8": b"\xff\xfe class A { }\n",
}


def source_of(data):
    """Give the source of.

    Args:
        data: The data.

    Returns:
        The result.
    """
    return Source("A.java", data, parse.parse(data))


def source_with(kind):
    """Give the source with.

    Args:
        kind: The kind.

    Returns:
        The result.
    """
    head = b"" if kind is None else f"// java-kind: {kind}\n".encode("utf-8")
    return source_of(head + BODY.encode("utf-8"))


def with_unit(unit):
    """Give the with unit.

    Args:
        unit: The unit.

    Returns:
        The result.
    """
    # A parsed file whose tree is the given one.
    source = source_of(STATES["parsed"])
    return dataclasses.replace(
        source, parsed=dataclasses.replace(source.parsed, unit=unit)
    )


class Marks(base.Rule):
    """A helper class for the tests: marks."""

    # Says one finding for any file it is asked to judge.
    rule_id = "JAV-FAKE-001"

    def check_source(self, source):
        """Check source.

        Args:
            source: The source.

        Returns:
            The result.
        """
        return base.report([base.Finding(1, 1, "marked")])


class Tokens(base.TokenRule):
    """A helper class for the tests: tokens."""

    rule_id = "JAV-FAKE-002"

    def check_tokens(self, found, source):
        """Check tokens.

        Args:
            found: The found.
            source: The source.

        Returns:
            The result.
        """
        words = [
            base.at_token(source, token, "a class")
            for token in found.tokens
            if token.text == "class"
        ]
        return base.report(
            words + [base.Finding(0, 0, str(len(found.comments)))]
        )


class Whole(base.TreeRule):
    """A helper class for the tests: whole."""

    rule_id = "JAV-FAKE-003"

    def check_tree(self, unit, source):
        """Check tree.

        Args:
            unit: The unit.
            source: The source.

        Returns:
            The result.
        """
        return base.report([base.at_node(source, unit, "the unit")])


class Calls(base.NodeRule):
    """A helper class for the tests: calls."""

    rule_id = "JAV-FAKE-004"
    node_types = (tree.MethodDecl, tree.ConstructorDecl)

    def check_node(self, node, parents, source):
        """Check node.

        Args:
            node: The node.
            parents: The parents.
            source: The source.

        Returns:
            The result.
        """
        shown = [type(item).__name__ for item in parents]
        return base.report([base.at_node(source, node, ",".join(shown))])


class Types(base.TypeRule):
    """A helper class for the tests: types."""

    rule_id = "JAV-FAKE-005"

    def check_type(self, declaration, enclosing, source):
        """Check type.

        Args:
            declaration: The declaration.
            enclosing: The enclosing.
            source: The source.

        Returns:
            The result.
        """
        depth = str(len(enclosing))
        return base.report([base.at_node(source, declaration, depth)])


class Members(base.MemberRule):
    """A helper class for the tests: members."""

    rule_id = "JAV-FAKE-006"

    def check_member(self, member, enclosing, source):
        """Check member.

        Args:
            member: The member.
            enclosing: The enclosing.
            source: The source.

        Returns:
            The result.
        """
        shown = type(member).__name__ + str(len(enclosing))
        return base.report([base.at_node(source, member, shown)])


BASES = (Marks, Tokens, Whole, Calls, Types, Members)


class TheStateGuard(unittest.TestCase):
    def test_a_rule_judges_the_parsed_state_by_default(self):
        for name, data in STATES.items():
            for cls in BASES:
                with self.subTest(state=name, rule=cls.__name__):
                    outcome = cls().check(source_of(data))
                    self.assertEqual(outcome.applicable, name == "parsed")

    def test_the_four_states_are_those_of_the_parser(self):
        found = {source_of(data).parsed.state for data in STATES.values()}
        self.assertEqual(found, set(STATES))

    def test_a_rule_that_declares_a_state_judges_it(self):
        for name, data in STATES.items():

            class Declares(Marks):
                states = (name,)

            outcome = Declares().check(source_of(data))
            self.assertTrue(outcome.applicable)
            for other, more in STATES.items():
                if other != name:
                    self.assertFalse(
                        Declares().check(source_of(more)).applicable
                    )

    def test_a_rule_can_judge_two_states(self):
        class Both(Marks):
            states = ("parsed", "not-parsed")

        found = [
            Both().check(source_of(data)).applicable
            for data in STATES.values()
        ]
        self.assertEqual(found, [True, False, True, False])

    def test_a_tree_rule_with_a_state_that_has_no_tree_is_not_applicable(self):
        for cls in (Tokens, Whole, Calls, Types, Members):

            class Wide(cls):
                states = tuple(STATES)

            for name in ("newer", "not-parsed", "not-utf8"):
                with self.subTest(rule=cls.__name__, state=name):
                    self.assertEqual(
                        Wide().check(source_of(STATES[name])), base.Outcome()
                    )

    def test_a_file_that_is_not_utf8_is_judged_by_a_rule_that_says_so(self):
        class Bytes(Marks):
            states = ("not-utf8",)

        self.assertTrue(
            Bytes().check(source_of(STATES["not-utf8"])).applicable
        )


class TheOlderShorthand(unittest.TestCase):
    def test_a_rule_that_judges_unparsed_files_is_judged_in_every_state(self):
        class Every(Marks):
            judges_unparsed = True

        for name, data in STATES.items():
            with self.subTest(state=name):
                self.assertTrue(Every().check(source_of(data)).applicable)


class TheKindGuard(unittest.TestCase):
    def test_a_rule_for_every_kind_judges_every_kind_and_no_kind(self):
        for cls in BASES:
            for kind in ("application", "library", "test", None):
                with self.subTest(rule=cls.__name__, kind=kind):
                    self.assertTrue(cls().check(source_with(kind)).applicable)

    def test_a_rule_for_one_kind_judges_that_kind_only(self):
        for letter, name in (
            ("A", "application"),
            ("L", "library"),
            ("T", "test"),
        ):

            class One(Marks):
                profiles = (letter,)

            for kind in ("application", "library", "test", None):
                with self.subTest(letters=letter, kind=kind):
                    outcome = One().check(source_with(kind))
                    self.assertEqual(outcome.applicable, kind == name)

    def test_a_rule_for_two_kinds_does_not_judge_a_file_with_no_kind(self):
        class Two(Marks):
            profiles = ("A", "L")

        self.assertFalse(Two().check(source_with(None)).applicable)
        self.assertTrue(Two().check(source_with("library")).applicable)
        self.assertFalse(Two().check(source_with("test")).applicable)

    def test_the_kind_guard_comes_before_the_hook(self):
        class Raises(Marks):
            profiles = ("T",)

            def check_source(self, source):
                raise AssertionError("the hook was called")

        self.assertEqual(
            Raises().check(source_with("library")), base.Outcome()
        )


class TheFinalCheck(unittest.TestCase):
    def test_check_and_the_hooks_of_the_bases_are_final(self):
        self.assertTrue(base.Rule.check.__final__)
        for cls in (base.TokenRule, base.TreeRule):
            self.assertTrue(cls.check_source.__final__)
        for cls in (base.NodeRule, base.TypeRule, base.MemberRule):
            self.assertTrue(cls.check_tree.__final__)

    def test_a_rule_without_its_hook_cannot_be_built(self):
        for cls in (
            base.Rule,
            base.TokenRule,
            base.TreeRule,
            base.NodeRule,
            base.TypeRule,
            base.MemberRule,
        ):
            with self.subTest(base=cls.__name__):
                with self.assertRaises(TypeError):
                    cls()

    def test_the_short_identifier_has_no_prefix(self):
        self.assertEqual(Marks().short_id, "FAKE-001")


class ThePositions(unittest.TestCase):
    def test_a_token_is_found_at_its_line_and_column(self):
        outcome = Tokens().check(source_of(STATES["parsed"]))
        places = [(item.line, item.column) for item in outcome.findings[:-1]]
        self.assertEqual(places, [(2, 1), (6, 16), (7, 5)])
        self.assertEqual(outcome.findings[-1].detail, "1")

    def test_a_node_is_found_at_its_first_token(self):
        outcome = Members().check(source_of(STATES["parsed"]))
        places = [(item.line, item.column) for item in outcome.findings]
        self.assertEqual(places, [(4, 5), (5, 5), (6, 5), (6, 26), (7, 15)])

    def test_an_empty_file_has_a_unit_at_line_1_column_1(self):
        empty = source_of(b"// java-kind: library\n")
        found = Whole().check(empty)
        self.assertEqual(
            (found.findings[0].line, found.findings[0].column), (1, 1)
        )

    def test_a_crlf_file_counts_lines_at_each_ending(self):
        data = b"// java-kind: library\r\nclass A {\r\n  void f() { }\r\n}\r\n"
        found = Members().check(source_of(data))
        self.assertEqual(
            (found.findings[0].line, found.findings[0].column), (3, 3)
        )


class TheHelpers(unittest.TestCase):
    def test_report_is_applicable_even_with_no_finding(self):
        self.assertEqual(base.report([]), base.Outcome(True, ()))

    def test_combine_of_nothing_is_not_applicable(self):
        self.assertEqual(base.combine([]), base.Outcome())

    def test_combine_joins_in_order_and_is_applicable_when_any_is(self):
        one, two = base.Finding(1, 1, "a"), base.Finding(2, 2, "b")
        joined = base.combine(
            [
                base.Outcome(),
                base.report([one]),
                base.Outcome(),
                base.report([two]),
            ]
        )
        self.assertEqual(joined, base.Outcome(True, (one, two)))

    def test_combine_of_applicable_outcomes_with_no_finding_is_applicable(
        self,
    ):
        self.assertEqual(
            base.combine([base.report([])]), base.Outcome(True, ())
        )

    def test_the_helpers_are_exported(self):
        for name in (
            "at_node",
            "at_token",
            "report",
            "combine",
            "Outcome",
            "Finding",
            "NodeRule",
            "TypeRule",
            "MemberRule",
        ):
            self.assertIn(name, base.__all__)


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
            node_types = (tree.EmptyStatement,)

            def check_node(self, node, parents, source):
                return base.report([base.Finding(1, 1, str(len(parents)))])

        found = Deepest().check(with_unit(deep(DEPTH, leaf())))
        self.assertEqual(
            [item.detail for item in found.findings], [str(DEPTH)]
        )

    def test_a_type_and_a_member_at_the_bottom_of_a_deep_tree_are_found(self):
        cls = dataclasses.replace(make(tree.ClassDecl, False), members=())
        method = make(tree.MethodDecl, False)
        cls = dataclasses.replace(cls, members=(method,))
        source = with_unit(deep(DEPTH, cls))
        self.assertEqual(Types().check(source).findings[0].detail, "0")
        self.assertEqual(
            Members().check(source).findings[0].detail, "MethodDecl1"
        )

    def test_every_type_of_a_chain_of_nested_types_is_visited(self):
        built = dataclasses.replace(make(tree.ClassDecl, False), members=())
        for _ in range(300):
            built = dataclasses.replace(
                make(tree.ClassDecl, False), members=(built,)
            )
        unit = make(tree.CompilationUnit, False)
        unit = dataclasses.replace(unit, types=(built,))
        found = Types().check(with_unit(unit))
        self.assertEqual(len(found.findings), 301)
        self.assertEqual(found.findings[-1].detail, "300")
