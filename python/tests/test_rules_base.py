# python-kind: test
"""The rule bases and their guards (C-3), on fake rules."""

import ast
from typing import override
import unittest

from pythoncheck.rules import base
from pythoncheck.sources import Source
from pythoncheck.syntax import parse


def _source(text: str, kind: str | None = "library") -> Source:
    head = f"# python-kind: {kind}\n" if kind else ""
    data = (head + text).encode("utf-8")
    return Source("a.py", data, parse.parse(data))


class _ByteRule(base.Rule):
    rule_id = "PYT-FAKE-001"

    @override
    def check_source(self, source):
        return base.Outcome(True, (base.Finding(1, 1, "bytes"),))


class _OnlyScripts(_ByteRule):
    rule_id = "PYT-FAKE-002"
    profiles = ("S",)


class _ScriptsAndTests(_ByteRule):
    rule_id = "PYT-FAKE-003"
    profiles = ("S", "T")


class _Tokens(base.TokenRule):
    rule_id = "PYT-FAKE-004"

    @override
    def check_tokens(self, found, source):
        return base.Outcome(True, (base.Finding(1, 1, f"{len(found)}"),))


class _Tree(base.TreeRule):
    rule_id = "PYT-FAKE-005"

    @override
    def check_tree(self, tree, source):
        return base.Outcome(True, (base.Finding(1, 1, type(tree).__name__),))


class _Functions(base.NodeRule):
    rule_id = "PYT-FAKE-006"
    node_types = (ast.FunctionDef,)

    @override
    def check_node(self, node, parents, source):
        found = (base.at_node(source, node, "function"),)
        return base.Outcome(True, found)


class _Silent(base.NodeRule):
    rule_id = "PYT-FAKE-007"
    node_types = (ast.ClassDef,)

    @override
    def check_node(self, node, parents, source):
        return base.Outcome(True)


class TheProfileGuard(unittest.TestCase):
    def test_a_rule_for_all_profiles_judges_every_profile(self):
        for kind in ("script", "library", "test"):
            with self.subTest(kind=kind):
                self.assertTrue(_ByteRule().check(_source("x = 1\n", kind))
                                .applicable)

    def test_a_rule_for_all_profiles_judges_a_file_with_no_declaration(self):
        self.assertTrue(_ByteRule().check(_source("x = 1\n", None)).applicable)

    def test_a_rule_for_one_profile_judges_only_that_profile(self):
        rule = _OnlyScripts()
        self.assertTrue(rule.check(_source("x = 1\n", "script")).applicable)
        self.assertEqual(rule.check(_source("x = 1\n", "library")),
                         base.Outcome())
        self.assertEqual(rule.check(_source("x = 1\n", "test")),
                         base.Outcome())

    def test_a_file_with_no_declaration_gets_the_all_profile_rules_only(self):
        self.assertEqual(_OnlyScripts().check(_source("x = 1\n", None)),
                         base.Outcome())
        self.assertEqual(_ScriptsAndTests().check(_source("x = 1\n", None)),
                         base.Outcome())

    def test_two_profiles(self):
        rule = _ScriptsAndTests()
        self.assertTrue(rule.check(_source("x = 1\n", "test")).applicable)
        self.assertFalse(rule.check(_source("x = 1\n", "library")).applicable)

    def test_an_unknown_declaration_is_no_declaration(self):
        text = _source("x = 1\n", "other")
        self.assertFalse(_OnlyScripts().check(text).applicable)
        self.assertTrue(_ByteRule().check(text).applicable)


class TheBase(unittest.TestCase):
    def test_the_hook_is_not_written_by_the_base(self):
        with self.assertRaises(TypeError):
            base.Rule()

    def test_every_base_leaves_its_hook_to_the_rule(self):
        for kind in (base.TokenRule, base.TreeRule, base.NodeRule):
            with (
                self.subTest(kind=kind.__name__),
                self.assertRaises(TypeError),
            ):
                kind()

    def test_the_short_id_and_the_name(self):
        self.assertEqual(_ByteRule().short_id, "FAKE-001")
        self.assertEqual(repr(_ByteRule()), "<_ByteRule PYT-FAKE-001>")

    def test_check_is_final(self):
        self.assertTrue(base.Rule.check.__final__)

    def test_an_outcome_is_not_applicable_by_default(self):
        self.assertFalse(base.Outcome().applicable)
        self.assertEqual(base.Outcome().findings, ())

    def test_an_outcome_and_a_finding_do_not_change(self):
        with self.assertRaises(AttributeError):
            base.Outcome().applicable = True
        with self.assertRaises(AttributeError):
            base.Finding(1, 1, "x").line = 2


class TheParseGuard(unittest.TestCase):
    def test_a_token_rule_gets_the_tokens(self):
        outcome = _Tokens().check(_source("x = 1\n"))
        self.assertTrue(outcome.applicable)
        self.assertNotEqual(outcome.findings[0].detail, "0")

    def test_a_token_rule_is_not_applicable_without_tokens(self):
        for text in (b"\xff\xfe", b"# python-kind: library\nx = t'a'\n"):
            with self.subTest(text=text):
                found = Source("a.py", text, parse.parse(text))
                self.assertEqual(_Tokens().check(found), base.Outcome())

    def test_a_token_rule_is_not_applicable_when_the_tree_does_not_parse(
        self,
    ):
        self.assertEqual(_Tokens().check(_source("def f(:\n")),
                         base.Outcome())

    def test_a_rule_that_judges_a_file_that_does_not_parse_still_does(self):
        rule = type("U", (_ByteRule,), {"judges_unparsed": True})()
        self.assertTrue(rule.check(_source("def f(:\n")).applicable)
        self.assertFalse(_ByteRule().check(_source("def f(:\n")).applicable)

    def test_a_tree_rule_gets_the_module(self):
        outcome = _Tree().check(_source("x = 1\n"))
        self.assertEqual(outcome.findings[0].detail, "Module")

    def test_a_tree_rule_is_not_applicable_when_the_file_does_not_parse(self):
        self.assertEqual(_Tree().check(_source("def f(:\n")), base.Outcome())
        self.assertEqual(_Tree().check(_source("x = t'a'\n")), base.Outcome())

    def test_the_profile_guard_comes_first(self):
        rule = type("T", (_Tree,), {"profiles": ("S",)})()
        self.assertEqual(
            rule.check(_source("def f(:\n", "library")), base.Outcome())


class TheNodeRule(unittest.TestCase):
    def test_each_node_of_the_wanted_types_is_judged(self):
        text = "def a(): pass\nclass C:\n    def b(self): pass\nx = 1\n"
        outcome = _Functions().check(_source(text))
        self.assertTrue(outcome.applicable)
        self.assertEqual(
            [(item.line, item.column) for item in outcome.findings],
            [(2, 1), (4, 5)],
        )

    def test_a_file_with_no_such_node_is_not_applicable(self):
        self.assertEqual(_Functions().check(_source("x = 1\n")),
                         base.Outcome())

    def test_a_node_judged_with_no_finding_is_applicable(self):
        outcome = _Silent().check(_source("class C: pass\n"))
        self.assertEqual(outcome, base.Outcome(True, ()))

    def test_the_parents_run_from_the_module_to_the_parent(self):
        seen = []

        class Probe(base.NodeRule):
            rule_id = "PYT-FAKE-008"
            node_types = (ast.Name,)

            def check_node(self, node, parents, source):
                seen.append([type(parent).__name__ for parent in parents])
                return base.Outcome(True)

        Probe().check(_source("def f():\n    return x\n"))
        self.assertEqual(seen, [["Module", "FunctionDef", "Return"]])


class TheWalk(unittest.TestCase):
    def test_a_node_comes_before_its_children_in_source_order(self):
        tree = ast.parse("a = b + c\nd = 1\n")
        order = [type(number).__name__ for number, _ in base.walk(tree)]
        self.assertEqual(
            order,
            ["Module", "Assign", "Name", "Store", "BinOp", "Name", "Load",
             "Add", "Name", "Load", "Assign", "Name", "Store", "Constant"],
        )

    def test_the_root_has_no_parents(self):
        (node, parents), *_ = list(base.walk(ast.parse("x = 1\n")))
        self.assertIsInstance(node, ast.Module)
        self.assertEqual(parents, ())

    def test_a_very_deep_tree_does_not_use_the_stack(self):
        text = "x = " + " + ".join(["a"] * 3000) + "\n"
        count = sum(1 for _ in base.walk(ast.parse(text)))
        self.assertGreater(count, 6000)


class ThePositions(unittest.TestCase):
    def test_a_node_column_counts_characters_from_1(self):
        found = _source("x = 1\n  y = 2\n".replace("  y", "y"))
        tree = found.parsed.module
        self.assertEqual(base.at_node(found, tree.body[0], "d"),
                         base.Finding(2, 1, "d"))

    def test_a_multi_byte_character_is_one_column(self):
        found = _source("s = '\u00e9\u00e9\u20ac'; y = 1\n")
        node = found.parsed.module.body[1]
        self.assertEqual(node.col_offset, 15)
        self.assertEqual(base.at_node(found, node, "d").column, 12)

    def test_a_token_position_counts_from_1(self):
        found = _source("x = 1\n")
        (token,) = [
            item for item in found.parsed.tokens.tokens if item.text == "x"
        ]
        self.assertEqual(base.at_token(token, "d"), base.Finding(2, 1, "d"))

    def test_a_token_after_a_wide_character(self):
        found = _source("s = '\u20ac'; y = 1\n")
        names = [
            item for item in found.parsed.tokens.tokens if item.text == "y"
        ]
        self.assertEqual(base.at_token(names[0], "d").column, 10)


class TheCombine(unittest.TestCase):
    def test_nothing_is_not_applicable(self):
        self.assertEqual(base.combine([]), base.Outcome())

    def test_one_applicable_part_makes_the_whole_applicable(self):
        one = base.Finding(1, 1, "a")
        two = base.Finding(2, 1, "b")
        outcome = base.combine([base.Outcome(), base.Outcome(True, (one,)),
                                base.Outcome(True, (two,))])
        self.assertEqual(outcome, base.Outcome(True, (one, two)))
