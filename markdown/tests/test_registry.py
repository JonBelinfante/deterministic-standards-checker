# python-kind: test
"""The registry, with fake families.

The real families are patched out, so no test depends on how many
rules are registered.
"""

from collections.abc import Sequence
import types
from typing import override
import unittest
from unittest import mock

from markdowncheck.rules import base, registry
from markdowncheck.sources import Source


class _First(base.Rule):
    rule_id = "MKD-FAKE-001"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        return base.Outcome()


class _Second(_First):
    rule_id = "MKD-FAKE-002"


class _Third(_First):
    rule_id = "MKD-FAKE-003"


class _SecondAgain(_First):
    rule_id = "MKD-FAKE-002"


def _made(*families: Sequence[type[base.Rule]]) -> tuple[base.Rule, ...]:
    fakes = tuple(types.SimpleNamespace(RULES=rules) for rules in families)
    with mock.patch.object(registry, "FAMILIES", fakes):
        return registry.all_rules()


class TheRules(unittest.TestCase):
    def test_no_families_give_no_rules(self):
        self.assertEqual(_made(), ())

    def test_one_rule_is_made(self):
        self.assertEqual([type(rule) for rule in _made((_First,))], [_First])

    def test_the_rules_of_every_family_are_sorted_by_identifier(self):
        rules = _made((_Third, _First), (_Second,))
        self.assertEqual(
            [type(rule) for rule in rules], [_First, _Second, _Third]
        )


class ARepeatedIdentifier(unittest.TestCase):
    def test_it_is_refused_in_one_family(self):
        with self.assertRaisesRegex(ValueError, "MKD-FAKE-002 appears twice"):
            _made((_Second, _SecondAgain))

    def test_it_is_refused_across_two_families(self):
        with self.assertRaisesRegex(ValueError, "MKD-FAKE-002 appears twice"):
            _made((_Third, _Second), (_First, _SecondAgain))
