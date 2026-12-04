# python-kind: test
"""Test that the trail shows what every rule does.

Part of the trail tests (decision 017, PRD F11 and AC22); see the test
strategy, section 8.2.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path
import pkgutil
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from bashcheck.trail import render
from tests.helpers import read_bytes
from tests.trail_support import COMFORT, GOLDEN, RULE_IDS, go


def _ungated():
    """Give the rule catalogue with every rule open to every tier.

    The rule catalogue with every rule open to every tier. The golden
    cases are fragments too small to select a tier, so for them (as in
    test_golden.py) a tier-limited rule is run directly. Only the tier
    gate is removed.

    Returns:
        The catalogue.
    """
    data = json.loads(
        pkgutil.get_data("bashcheck", "data/rules.json").decode("utf-8")
    )
    for rule in data["rules"]:
        rule["tiers"] = "all"
    return Catalogue(data)


UNGATED = _ungated()

_TRAILS: dict[tuple[str, str], list[dict[str, object]]] = {}


def one_rule_trail(rule, path):
    """Give the trail of one rule on one golden case.

    The trail of one rule on one golden case, through the real
    orchestrator and the real trail renderer. Each case is run once for
    all the tests that read it.

    Args:
        rule: The rule.
        path: The case.

    Returns:
        The records.
    """
    if (rule.rule_id, path) not in _TRAILS:
        _TRAILS[(rule.rule_id, path)] = _one_rule_trail(rule, path)
    return _TRAILS[(rule.rule_id, path)]


def _one_rule_trail(rule, path):
    verdict = Orchestrator(UNGATED, [rule], Thresholds()).check(
        [SourceFile(Path(path).name, read_bytes(path))]
    )
    return [
        json.loads(line)
        for line in render(verdict).splitlines()
        if '"record":"rule"' in line
    ][0]


def expected_positions(path):
    """Read the recorded finding positions of a case.

    Args:
        path: The case.

    Returns:
        The positions.
    """
    with open(path[:-3] + ".expected", encoding="utf-8") as handle:
        return [
            tuple(int(number) for number in word.split(":"))
            for word in handle.read().split()
        ]


# Rules that are applicable only when they have a finding, so the trail
# can never show them as `clean`. The trail made this visible. It is how
# the rule is written, and changing it is a change to the rule's
# behaviour (decision 010).
NEVER_CLEAN = {
    "BSH-FLO-006": (
        "applicable only where a `$?` is tested outside a trap handler; "
        "every such use is a finding, and a permitted use does not make "
        "the rule applicable"
    )
}


class TheTrailShowsWhatEveryRuleDoes(unittest.TestCase):
    """Check the trail against the golden cases.

    Proof of behaviour: the trail says, for each rule, what the golden
    cases say it must do.
    """

    def cases(self, kind):
        for rule in all_rules():
            paths = sorted(
                glob.glob(str(Path(GOLDEN, rule.rule_id, kind, "*.sh")))
            )
            for path in paths:
                yield rule, path

    def test_a_failing_case_is_reported_as_findings_at_the_recorded_positions(
        self,
    ):
        checked = 0
        for rule, path in self.cases("fail"):
            record = one_rule_trail(rule, path)
            with self.subTest(rule=rule.rule_id, case=Path(path).name):
                self.assertEqual(record["outcome"], "findings")
                self.assertEqual(
                    [tuple(position) for position in record["at"]],
                    expected_positions(path),
                )
                self.assertEqual(
                    record["findings"], len(expected_positions(path))
                )
            checked += 1
        self.assertGreaterEqual(
            checked, 500
        )  # a floor, so no case is silently skipped

    def test_a_passing_case_is_never_reported_as_findings(self):
        checked = 0
        for rule, path in self.cases("pass"):
            record = one_rule_trail(rule, path)
            with self.subTest(rule=rule.rule_id, case=Path(path).name):
                self.assertIn(record["outcome"], ("clean", "not-applicable"))
                self.assertNotIn("at", record)
            checked += 1
        self.assertGreaterEqual(checked, 500)

    def test_every_rule_is_shown_to_find_a_fault(self):
        found = set()
        for rule, path in self.cases("fail"):
            if one_rule_trail(rule, path)["outcome"] == "findings":
                found.add(rule.rule_id)
        self.assertEqual(sorted(found), RULE_IDS)

    def test_every_rule_is_shown_to_apply_and_find_nothing_somewhere(self):
        """Show each rule to be clean at least once.

        Across the passing cases and the reference scripts, each rule is
        `clean` at least once: it can run to the end and say nothing, so
        a rule that only ever skipped itself would be caught.
        """
        clean = set()
        for rule, path in self.cases("pass"):
            if one_rule_trail(rule, path)["outcome"] == "clean":
                clean.add(rule.rule_id)
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            clean |= {
                record["rule"]
                for record in ran.records
                if record["record"] == "rule" and record["outcome"] == "clean"
            }
        self.assertEqual(
            sorted(set(RULE_IDS) - clean - set(NEVER_CLEAN)),
            [],
            "rules never seen applying and finding nothing",
        )
        self.assertEqual(
            sorted(clean & set(NEVER_CLEAN)),
            [],
            "a rule listed in NEVER_CLEAN has now been seen "
            "clean: update the list",
        )


class TheReferenceScriptsAreShownToBeExercised(unittest.TestCase):
    """Check the reference scripts in the trail (AC13, AC22).

    AC13 and AC22 together: all five reference scripts pass, and the
    trail shows every rule ran on each.
    """

    def test_no_rule_finds_anything_and_every_rule_has_a_record(self):
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            rules = [
                record for record in ran.records if record["record"] == "rule"
            ]
            with self.subTest(script=Path(path).name):
                self.assertEqual(ran.code, 0)
                self.assertEqual(len(rules), len(RULE_IDS))
                self.assertEqual(
                    [
                        record
                        for record in rules
                        if record["outcome"] == "findings"
                    ],
                    [],
                )
                self.assertEqual(ran.records[-1]["result"], "pass")

    def test_the_tier_gate_shows_in_the_trail(self):
        """Show the tier gate in the trail.

        Thirteen rules are limited to a higher tier: eleven to medium
        and large, two to large only. A small script shows all thirteen
        as outside its tier, a medium one the two large-only, and a
        large one none.
        """
        outside = {}
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            tier = next(
                record["tier"]
                for record in ran.records
                if record["record"] == "file"
            )
            outside[tier] = sum(
                1
                for record in ran.records
                if record["record"] == "rule"
                and record.get("reason") == "outside-tier"
            )
        self.assertEqual(
            outside, {"small": 13, "medium": 2, "large": 0, None: 13}
        )  # None: runtime.sh, a library has no tier
