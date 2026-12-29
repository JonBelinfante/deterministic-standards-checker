# python-kind: test
"""The rule bases: guards, positions and helpers (C-3)."""

import dataclasses
import unittest

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import parse, tree_decls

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
    """Make a source from bytes.

    Args:
        data: The bytes of the file.

    Returns:
        The source of the file.
    """
    return Source("A.java", data, parse.parse(data))


def source_with(kind):
    """Make a source whose first line names a kind.

    Args:
        kind: The `java-kind` of the file.

    Returns:
        The source of the file.
    """
    head = b"" if kind is None else f"// java-kind: {kind}\n".encode("utf-8")
    return source_of(head + BODY.encode("utf-8"))


def with_unit(unit):
    """Make a parsed source whose tree is the given unit.

    Args:
        unit: The compilation unit.

    Returns:
        The source with that tree.
    """
    # A parsed file whose tree is the given one.
    source = source_of(STATES["parsed"])
    return dataclasses.replace(
        source, parsed=dataclasses.replace(source.parsed, unit=unit)
    )


class Marks(base.Rule):
    """A rule on the plain base: one finding for any file."""

    # Says one finding for any file it is asked to judge.
    rule_id = "JAV-FAKE-001"

    def check_source(self, source):
        """Report one finding, whatever the file.

        Args:
            source: The file being judged.

        Returns:
            One finding at line 1, column 1.
        """
        return base.report([base.Finding(1, 1, "marked")])


class Tokens(base.TokenRule):
    """A token rule: a finding at each `class` and the comment count."""

    rule_id = "JAV-FAKE-002"

    def check_tokens(self, found, source):
        """Report each `class` token, and the number of comments.

        Args:
            found: The tokens and comments of the file.
            source: The file being judged.

        Returns:
            A finding at each `class` token, and one with the count.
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
    """A tree rule: one finding at the compilation unit."""

    rule_id = "JAV-FAKE-003"

    def check_tree(self, unit, source):
        """Report the compilation unit.

        Args:
            unit: The root of the tree.
            source: The file being judged.

        Returns:
            One finding at the unit.
        """
        return base.report([base.at_node(source, unit, "the unit")])


class Calls(base.NodeRule):
    """A node rule over methods and constructors: names the parents."""

    rule_id = "JAV-FAKE-004"
    node_types = (tree_decls.MethodDecl, tree_decls.ConstructorDecl)

    def check_node(self, node, parents, source):
        """Report a node with the kinds of the nodes above it.

        Args:
            node: The method or constructor.
            parents: The nodes above it, outermost first.
            source: The file being judged.

        Returns:
            A finding whose detail lists the kinds of the parents.
        """
        shown = [type(item).__name__ for item in parents]
        return base.report([base.at_node(source, node, ",".join(shown))])


class Types(base.TypeRule):
    """A type rule: gives the depth of each type."""

    rule_id = "JAV-FAKE-005"

    def check_type(self, declaration, enclosing, source):
        """Report a type with the number of types around it.

        Args:
            declaration: The type declaration.
            enclosing: The types around it.
            source: The file being judged.

        Returns:
            A finding whose detail is the depth.
        """
        depth = str(len(enclosing))
        return base.report([base.at_node(source, declaration, depth)])


class Members(base.MemberRule):
    """A member rule: gives the kind of each member and its depth."""

    rule_id = "JAV-FAKE-006"

    def check_member(self, member, enclosing, source):
        """Report a member with its kind and the types around it.

        Args:
            member: The method, constructor or initialiser.
            enclosing: The types around it.
            source: The file being judged.

        Returns:
            A finding whose detail is the kind and the depth.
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
            with self.subTest(base=cls.__name__), self.assertRaises(TypeError):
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
