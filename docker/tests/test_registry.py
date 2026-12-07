# python-kind: test
"""The rule interface and the registry (P0-5; test strategy 7a).

Every rule is a subclass of one hook base, overrides one hook, never
overrides `check`, and is in the catalogue once. Every catalogue rule is
registered.
"""
import inspect
import unittest

from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.rules.base import (
    InstructionRule,
    Outcome,
    Rule,
    RunRule,
    StageRule,
    TreeRule,
)
from dockerfilecheck.rules.registry import RULES

HOOKS = (
    "check_source",
    "check_tree",
    "check_stage",
    "check_instruction",
    "check_run",
)


def _defined_by(rule_class):
    """Give the names a class defines itself.

    Args:
        rule_class: The class.

    Returns:
        The names, without the inherited ones.
    """
    return {
        attribute.name
        for attribute in inspect.classify_class_attrs(rule_class)
        if attribute.defining_class is rule_class
    }


def defects(rule_class):
    """Give the reasons a rule class breaks the interface.

    Args:
        rule_class: The class.

    Returns:
        The reasons. Empty when it keeps the interface.
    """
    found = []
    if not issubclass(rule_class, Rule):
        found.append("is not a Rule")
    own = _defined_by(rule_class)
    if "check" in own:
        found.append("overrides check")
    defined = [hook for hook in HOOKS if hook in own]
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

    def test_every_catalogue_rule_is_registered(self):
        registered = {cls.rule_id for cls in RULES}
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertIn(rule.id, registered)

    def test_the_rule_ids_have_the_family_and_number_form(self):
        for cls in RULES:
            with self.subTest(rule=cls.__name__):
                self.assertRegex(cls.rule_id, r"^DKF-[A-Z]+-\d{3}$")

    def test_a_class_that_overrides_check_is_refused(self):
        class Bad(Rule):
            rule_id = "DKF-TEST-001"

            def check(self, source):
                return Outcome()

            def check_source(self, source):
                return Outcome()

        self.assertIn("overrides check", defects(Bad))

    def test_a_class_with_no_hook_or_two_hooks_is_refused(self):
        class Empty(Rule):
            rule_id = "DKF-TEST-001"

        class Two(TreeRule):
            rule_id = "DKF-TEST-001"

            def check_tree(self, dockerfile, source):
                return Outcome()

            def check_stage(self, stage, dockerfile, source):
                return Outcome()

        self.assertIn("defines 0 hooks, not one", defects(Empty))
        self.assertIn("defines 2 hooks, not one", defects(Two))

    def test_each_base_class_is_a_rule(self):
        for base in (TreeRule, StageRule, InstructionRule, RunRule):
            self.assertTrue(issubclass(base, Rule))
