# python-kind: test
"""The list of rules, and its agreement with the catalogue (C-7)."""

import types
from typing import override
import unittest
from unittest import mock

from javacheck import catalogue, config
from javacheck.rules import base, registry


class _Stub(base.Rule):
    # A rule that judges nothing.

    @override
    def check_source(self, source):
        return base.Outcome()


class _Early(_Stub):
    rule_id = "JAV-FAKE-001"


class _Late(_Stub):
    rule_id = "JAV-FAKE-009"


class _Other(_Stub):
    rule_id = "JAV-OTHER-002"


def _family(*classes) -> types.SimpleNamespace:
    return types.SimpleNamespace(RULES=classes)


class TheList(unittest.TestCase):
    def test_it_lists_the_rules_that_are_built(self):
        found = registry.all_rules()
        self.assertTrue(all(isinstance(rule, base.Rule) for rule in found))

    def test_the_rules_are_sorted_whatever_the_order_of_the_families(self):
        for families in (
            (_family(_Late, _Early), _family(_Other)),
            (_family(_Other), _family(_Early, _Late)),
        ):
            with mock.patch.object(registry, "FAMILIES", families):
                ids = [rule.rule_id for rule in registry.all_rules()]
            self.assertEqual(
                ids, ["JAV-FAKE-001", "JAV-FAKE-009", "JAV-OTHER-002"]
            )

    def test_each_rule_is_an_instance_of_its_class(self):
        with mock.patch.object(registry, "FAMILIES", (_family(_Early),)):
            (rule,) = registry.all_rules()
        self.assertIsInstance(rule, _Early)

    def test_a_rule_listed_twice_is_refused(self):
        twice = (_family(_Early), _family(_Early))
        with (
            mock.patch.object(registry, "FAMILIES", twice),
            self.assertRaises(ValueError),
        ):
            registry.all_rules()

    def test_each_rule_is_built_with_the_limits_in_force(self):
        limits = config.Thresholds(max_file_lines=7)
        with mock.patch.object(registry, "FAMILIES", (_family(_Early),)):
            (rule,) = registry.all_rules(limits)
            (plain,) = registry.all_rules()
        self.assertIs(rule.limits, limits)
        self.assertEqual(plain.limits, config.Thresholds())

    def test_no_families_give_no_rules(self):
        with mock.patch.object(registry, "FAMILIES", ()):
            self.assertEqual(registry.all_rules(), ())


class TheCatalogue(unittest.TestCase):
    """What the registry and `rules.json` must say alike."""

    def setUp(self):
        self.data = catalogue.Catalogue.load()
        self.rules = registry.all_rules()

    def test_every_rule_class_has_an_entry_in_the_catalogue(self):
        for rule in self.rules:
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(self.data.has(rule.rule_id))

    def test_every_entry_in_the_catalogue_has_a_rule_class(self):
        built = {rule.rule_id for rule in self.rules}
        for info in self.data.rules:
            with self.subTest(rule=info.id):
                self.assertIn(info.id, built)

    def test_each_rule_applies_to_the_profiles_of_its_entry(self):
        for rule in self.rules:
            with self.subTest(rule=rule.rule_id):
                info = self.data.rule(rule.rule_id)
                self.assertEqual(rule.profiles, info.profiles)

    def test_no_rule_overrides_check(self):
        for rule in self.rules:
            with self.subTest(rule=rule.rule_id):
                self.assertNotIn("check", type(rule).__dict__)

    def test_each_rule_has_one_hook_of_its_base(self):
        for rule in self.rules:
            with self.subTest(rule=rule.rule_id):
                self.assertTrue(
                    any(
                        name in type(rule).__dict__
                        for name in (
                            "check_source",
                            "check_tokens",
                            "check_tree",
                            "check_node",
                            "check_type",
                            "check_member",
                        )
                    )
                )
