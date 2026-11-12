"""The reviewed behaviour of the whole checker on the hand-written awkward files (tests/data/<set>/verdicts.txt).

Refresh after an intended change with `python3 -B -m tools.snapshot`, and look at the diff: each line was reviewed
before it was kept.
"""
import os
import unittest

from tests.helpers import DATA
from tools.snapshot import FAMILIES, SETS, snapshot


class Snapshots(unittest.TestCase):
    def test_each_set_gives_the_recorded_verdicts(self):
        for name in SETS:
            folder = os.path.join(DATA, name)
            with open(os.path.join(folder, "verdicts.txt"), encoding="utf-8") as f:
                recorded = f.read()
            with self.subTest(set=name):
                self.assertEqual(snapshot(folder), recorded)

    def test_the_sets_are_not_empty(self):
        total = 0
        for name in SETS:
            with open(os.path.join(DATA, name, "verdicts.txt"), encoding="utf-8") as f:
                total += len(f.read().splitlines())
        self.assertGreaterEqual(total, 360)

    def test_every_rule_family_appears_in_some_snapshot(self):
        seen = set()
        for name in SETS:
            with open(os.path.join(DATA, name, "verdicts.txt"), encoding="utf-8") as f:
                for token in f.read().split():
                    if "@" in token:
                        seen.add(token.split("@")[0])
        from bashcheck.rules.registry import all_rules
        missing = sorted(r.id.replace("BSH-", "") for r in all_rules()
                         if r.id.split("-")[1] in FAMILIES and r.id.replace("BSH-", "") not in seen)
        self.assertEqual(missing, [], "rules that no awkward file makes fail")


if __name__ == "__main__":
    unittest.main()
