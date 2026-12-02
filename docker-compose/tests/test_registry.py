# python-kind: test
"""The rule interface and the registry (P0-5, F-7; test strategy section 7a): every rule is a subclass of one hook base,
overrides one hook, never overrides `check`, and is in the catalogue once."""

from __future__ import annotations

import unittest

from composecheck.catalogue import Catalogue
from composecheck.rules.base import Outcome, Rule, TreeRule
from composecheck.rules.registry import RULES
from composecheck.sources import SourceFile

HOOKS = ("check_source", "check_tree", "check_service")


def defects(cls):
    """The reasons a rule class breaks the interface. Empty when it keeps it."""
    found = []
    if not issubclass(cls, Rule):
        found.append("is not a Rule")
    if "check" in vars(cls):
        found.append("overrides check")
    defined = [hook for hook in HOOKS if hook in vars(cls)]
    if len(defined) != 1:
        found.append(f"defines {len(defined)} hooks, not one")
    return found


class TheRegistry(unittest.TestCase):
    def test_the_registry_is_a_list_of_rule_classes(self):
        self.assertIsInstance(RULES, list)
        for cls in RULES:
            with self.subTest(rule=cls.__name__):
                self.assertEqual(defects(cls), [])

    def test_every_registered_rule_is_in_the_catalogue_once(self):
        catalogue = Catalogue.load()
        ids = [cls.rule_id for cls in RULES]
        self.assertEqual(len(ids), len(set(ids)))
        for rule_id in ids:
            with self.subTest(rule=rule_id):
                self.assertTrue(catalogue.has(rule_id))

    def test_a_class_that_overrides_check_is_refused(self):
        class Bad(Rule):
            rule_id = "CMP-TEST-001"

            def check(self, source):
                return Outcome()

            def check_source(self, source):
                return Outcome()

        self.assertIn("overrides check", defects(Bad))

    def test_a_class_with_no_hook_is_refused(self):
        class Empty(Rule):
            rule_id = "CMP-TEST-001"

        self.assertIn("defines 0 hooks, not one", defects(Empty))


class TheTreeBase(unittest.TestCase):
    def test_a_component_is_not_applicable_when_complete_only(self):
        class CompleteOnly(TreeRule):
            rule_id = "CMP-TEST-001"
            complete_only = True

            def check_tree(self, tree, source):
                return Outcome(True)

        component = SourceFile("c.yaml", b"", "component", tree={})
        complete = SourceFile("f.yaml", b"", "complete", tree={})
        self.assertFalse(CompleteOnly().check(component).applicable)
        self.assertTrue(CompleteOnly().check(complete).applicable)

    def test_a_file_that_does_not_parse_is_not_applicable(self):
        class AnyTree(TreeRule):
            rule_id = "CMP-TEST-001"

            def check_tree(self, tree, source):
                return Outcome(True)

        self.assertFalse(
            AnyTree().check(
                SourceFile("f.yaml", b"", "complete", tree=None)
            ).applicable
        )
