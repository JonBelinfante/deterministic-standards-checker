# python-kind: test
"""Tests for bashcheck/catalogue.py, the rule data.

Tests for bashcheck/catalogue.py: the rule data the verdict draws its
reasons from.
"""
import copy
import json
import unittest

from bashcheck.catalogue import DEFAULT_PATH, Catalogue, CatalogueError


def data():
    """Load the rule data as plain objects.

    Returns:
        The rule data.
    """
    with open(DEFAULT_PATH, encoding="utf-8") as handle:
        return json.load(handle)


class TheStandardsData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = Catalogue.load()

    def test_the_standard_and_constitution(self):
        self.assertEqual(
            (
                self.cat.standard_name,
                self.cat.standard_version,
                self.cat.constitution_version,
            ),
            ("Bash standard", 8, 1),
        )

    def test_there_are_170_rules_and_8_principles(self):
        self.assertEqual(len(self.cat.rules), 170)
        self.assertEqual(
            sorted(self.cat.principles), [f"P{index}" for index in range(1, 9)]
        )

    def test_every_principle_is_served_by_at_least_one_rule(
        self,
    ):  # constitution: a principle with no rule is untested
        served = {
            principle
            for rule in self.cat.rules
            for principle in rule.principles
        }
        self.assertEqual(sorted(served), sorted(self.cat.principles))

    def test_every_rule_has_a_principle_a_reason_and_a_fix(
        self,
    ):  # PRD F10, AC5
        for rule in self.cat.rules:
            with self.subTest(rule=rule.id):
                self.assertTrue(
                    rule.principles
                    and rule.why.strip()
                    and rule.fix.strip()
                    and rule.text.strip()
                )

    def test_lookup_by_full_or_short_id(self):
        self.assertIs(self.cat.rule("BSH-FMT-001"), self.cat.rule("FMT-001"))
        self.assertTrue(self.cat.has("BSH-FMT-001"))
        self.assertFalse(self.cat.has("FMT-001"))
        with self.assertRaises(KeyError):
            self.cat.rule("FMT-999")

    def test_stage_is_a_whole_number(self):
        self.assertTrue(
            all(
                isinstance(rule.stage, int) and 1 <= rule.stage <= 6
                for rule in self.cat.rules
            )
        )


class Validation(unittest.TestCase):
    def broken(self, change):
        changed = copy.deepcopy(data())
        change(changed)
        return changed

    def test_a_rule_that_cites_an_unknown_principle(self):
        with self.assertRaisesRegex(CatalogueError, "unknown principle P9"):
            Catalogue(
                self.broken(
                    lambda doc: doc["rules"][0].update(principles=["P9"])
                )
            )

    def test_the_same_rule_twice(self):
        with self.assertRaisesRegex(CatalogueError, "appears twice"):
            Catalogue(
                self.broken(
                    lambda doc: doc["rules"].append(
                        copy.deepcopy(doc["rules"][0])
                    )
                )
            )

    def test_bad_tiers_and_profile(self):
        with self.assertRaisesRegex(CatalogueError, "tiers"):
            Catalogue(
                self.broken(lambda doc: doc["rules"][0].update(tiers="huge"))
            )
        with self.assertRaisesRegex(CatalogueError, "profile"):
            Catalogue(
                self.broken(lambda doc: doc["rules"][0].update(profile="Z"))
            )

    def test_a_rule_without_a_reason(self):
        with self.assertRaisesRegex(CatalogueError, "has no why"):
            Catalogue(
                self.broken(lambda doc: doc["rules"][0].update(why="  "))
            )

    def test_missing_parts(self):
        with self.assertRaisesRegex(CatalogueError, "malformed"):
            Catalogue(self.broken(lambda doc: doc.pop("principles")))
