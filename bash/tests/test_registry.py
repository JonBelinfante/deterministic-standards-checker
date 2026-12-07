# python-kind: test
"""Tests for the registry and the rule classes.

The registry and the rule classes: one class per rule, each with a
catalogue entry and golden cases.
"""
import inspect
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.rules.base import Outcome, Rule, TreeRule
from bashcheck.rules.registry import RULE_CLASSES, all_rules


def _defined_by(rule_class):
    """Give the names of the attributes a class defines itself.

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


class TheRegistry(unittest.TestCase):
    def test_every_class_is_a_rule_with_a_well_formed_id(self):
        for cls in RULE_CLASSES:
            with self.subTest(rule=cls.__name__):
                self.assertTrue(issubclass(cls, Rule))
                self.assertRegex(cls.rule_id, r"^BSH-[A-Z]{3}-\d{3}$")

    def test_no_id_is_registered_twice(self):
        ids = [cls.rule_id for cls in RULE_CLASSES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_rule_has_a_catalogue_entry(self):  # PRD F10, AC5
        catalogue = Catalogue.load()
        for rule in all_rules():
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(catalogue.has(rule.rule_id))

    def test_class_names_follow_the_id(self):
        # BSH-FMT-001 -> Fmt001, so a rule is easy to find from its ID
        # and back
        for cls in RULE_CLASSES:
            family, number = cls.rule_id.split("-")[1:]
            with self.subTest(rule=cls.rule_id):
                self.assertEqual(cls.__name__, family.capitalize() + number)

    def test_a_rule_lives_in_the_module_for_its_family(self):
        for cls in RULE_CLASSES:
            family = cls.rule_id.split("-")[1].lower()
            with self.subTest(rule=cls.rule_id):
                self.assertRegex(
                    cls.__module__, rf"^bashcheck\.rules\.{family}(_[a-z]+)?$"
                )

    def test_rules_come_out_in_id_order(self):
        ids = [rule.rule_id for rule in all_rules()]
        self.assertEqual(ids, sorted(ids))

    def test_every_rule_has_a_one_line_summary_in_its_docstring(self):
        for cls in RULE_CLASSES:
            with self.subTest(rule=cls.rule_id):
                self.assertTrue(cls.__doc__ and cls.__doc__.strip())

    def test_short_id(self):
        self.assertEqual(
            all_rules()[0].short_id, all_rules()[0].rule_id.replace("BSH-", "")
        )

    def test_the_base_class_refuses_to_run(self):
        with self.assertRaises(TypeError):
            Rule()

    def test_every_rule_has_a_class(self):
        self.assertGreaterEqual(len(RULE_CLASSES), 46)
        families = {}
        for cls in RULE_CLASSES:
            family = cls.rule_id.split("-")[1]
            families[family] = families.get(family, 0) + 1
        for family, count in {
            "BAN": 13,
            "FMT": 8,
            "LAY": 11,
            "PRS": 2,
            "QUO": 5,
            "WSP": 7,
        }.items():
            self.assertEqual(families[family], count)


class TheRuleInterfaceIsCommon(unittest.TestCase):
    """Check that every rule offers the one method called.

    The orchestrator calls one method on every rule, so every rule must
    offer exactly that.
    """

    def test_every_rule_is_called_the_same_way(self):
        for cls in RULE_CLASSES:
            with self.subTest(rule=cls.__name__):
                signature = inspect.signature(cls.check)
                self.assertEqual(
                    list(signature.parameters), ["self", "source", "config"]
                )

    def test_every_rule_returns_an_outcome(self):
        for cls in RULE_CLASSES:
            with self.subTest(rule=cls.__name__):
                self.assertIn(
                    inspect.signature(cls.check).return_annotation,
                    (Outcome, "Outcome"),
                )

    def test_a_rule_overrides_one_entry_point_and_never_two(self):
        for cls in RULE_CLASSES:
            with self.subTest(rule=cls.__name__):
                own = _defined_by(cls)
                self.assertFalse("check" in own and "check_tree" in own)
                self.assertFalse(
                    "check_tree" in own and "check_command" in own
                )

    def test_a_rule_that_works_on_the_tree_keeps_the_parse_guard(self):
        for cls in RULE_CLASSES:
            if issubclass(cls, TreeRule):
                with self.subTest(rule=cls.__name__):
                    self.assertNotIn("check", _defined_by(cls))
