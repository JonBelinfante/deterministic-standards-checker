# python-kind: test
"""Test the reviewed behaviour on the awkward files.

The reviewed behaviour of the whole checker on the hand-written awkward
files (tests/data/<set>/verdicts.txt).

Refresh after an intended change with `python3 -B -m tools.snapshot`,
and look at the diff: each line was reviewed before it was kept.
"""
from pathlib import Path
import unittest

from bashcheck.rules.registry import all_rules
from tests.helpers import DATA
from tools.snapshot import FAMILIES, SETS, snapshot


class _OneSetMixin:
    """Check that one set of awkward files gives the recorded verdicts.

    One set of awkward files gives the recorded verdicts. Each set is
    its own test class, so the coverage run (covtrace) can give each to
    a different worker.
    """

    name = ""

    def test_the_set_gives_the_recorded_verdicts(self):
        folder = str(Path(DATA, self.name))
        with open(
            str(Path(folder, "verdicts.txt")), encoding="utf-8"
        ) as handle:
            recorded = handle.read()
        self.assertEqual(snapshot(folder), recorded)


class TheLayoutSet(_OneSetMixin, unittest.TestCase):
    name = "layout"


class TheCasesSet(_OneSetMixin, unittest.TestCase):
    name = "cases"


class TheQuotingSet(_OneSetMixin, unittest.TestCase):
    name = "quoting"


class TheSecondQuotingSet(_OneSetMixin, unittest.TestCase):
    name = "quoting2"


class TheBansSet(_OneSetMixin, unittest.TestCase):
    name = "bans"


class TheWhitespaceSet(_OneSetMixin, unittest.TestCase):
    name = "whitespace"


class Snapshots(unittest.TestCase):
    def test_every_set_has_its_own_class(self):
        self.assertEqual(
            sorted(cls.name for cls in _OneSetMixin.__subclasses__()),
            sorted(SETS),
        )

    def test_the_sets_are_not_empty(self):
        total = 0
        for name in SETS:
            with open(
                str(Path(DATA, name, "verdicts.txt")), encoding="utf-8"
            ) as handle:
                total += len(handle.read().splitlines())
        self.assertGreaterEqual(total, 360)

    def test_every_rule_family_appears_in_some_snapshot(self):
        seen = set()
        for name in SETS:
            with open(
                str(Path(DATA, name, "verdicts.txt")), encoding="utf-8"
            ) as handle:
                seen.update(
                    token.split("@")[0]
                    for token in handle.read().split()
                    if "@" in token
                )

        missing = sorted(
            rule.rule_id.replace("BSH-", "")
            for rule in all_rules()
            if rule.rule_id.split("-")[1] in FAMILIES
            and rule.rule_id.replace("BSH-", "") not in seen
        )
        self.assertEqual(missing, [], "rules that no awkward file makes fail")
