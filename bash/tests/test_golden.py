"""Gate G2: every rule passes its golden cases (PRD AC6), and the comfort corpus passes in full (AC13).

The cases are in testdata/golden/BSH-<ID>/pass|fail/*.sh. Each has a .expected file listing the
`line:col` of that rule's findings; a passing case has none.
"""
import glob
import os
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile, load
from tests.helpers import TESTDATA, read

GOLDEN = os.path.join(TESTDATA, "golden")


def expected_positions(path):
    with open(path[:-3] + ".expected", encoding="utf-8") as f:
        return [tuple(int(n) for n in word.split(":")) for word in f.read().split()]


class EveryRuleHasPassAndFailCases(unittest.TestCase):
    def test_at_least_one_of_each(self):  # AC6
        for rule in all_rules():
            for kind in ("pass", "fail"):
                cases = glob.glob(os.path.join(GOLDEN, rule.id, kind, "*.sh"))
                with self.subTest(rule=rule.id, kind=kind):
                    self.assertTrue(cases, f"{rule.id} has no {kind} case in testdata/golden")

    def test_a_pass_case_has_no_findings_recorded_and_a_fail_case_has_some(self):
        for path in glob.glob(os.path.join(GOLDEN, "*", "pass", "*.sh")):
            self.assertEqual(expected_positions(path), [], path)
        for path in glob.glob(os.path.join(GOLDEN, "*", "fail", "*.sh")):
            self.assertTrue(expected_positions(path), path)


class EveryCaseGivesTheRecordedResult(unittest.TestCase):
    def test_each_rule_on_each_of_its_cases(self):
        total = 0
        for rule in all_rules():
            for kind in ("pass", "fail"):
                for path in sorted(glob.glob(os.path.join(GOLDEN, rule.id, kind, "*.sh"))):
                    total += 1
                    with open(path, "rb") as f:
                        source = SourceFile(os.path.basename(path), f.read())
                    got = [(f.line, f.column) for f in rule.check(source, Thresholds()).findings]
                    with self.subTest(rule=rule.id, case=os.path.relpath(path, GOLDEN)):
                        self.assertEqual(got, expected_positions(path))
        self.assertGreaterEqual(total, 50)  # a floor, so no case is silently skipped

    def test_the_whole_run_gives_the_same_result_for_a_rule_as_the_rule_alone(self):
        # the orchestrator adds ordering and reasons, never findings of its own
        orchestrator = Orchestrator(Catalogue.load(), all_rules(), Thresholds())
        for path in sorted(glob.glob(os.path.join(GOLDEN, "BSH-QUO-001", "fail", "*.sh"))):
            verdict = orchestrator.check(load(os.path.dirname(path), [path]))
            got = [(f.line, f.column) for f in verdict.files[0].findings if f.rule == "BSH-QUO-001"]
            with self.subTest(case=os.path.basename(path)):
                self.assertEqual(got, expected_positions(path))

    def test_the_whole_run_agrees_with_every_rule_for_a_rule_of_every_tier(self):
        # Every pass and fail sample, through the whole checker. A rule limited to the medium or large tier is
        # left out: its samples are fragments too small to select that tier (see docs/design/bash-checker-test-strategy.md).
        catalogue = Catalogue.load()
        orchestrator = Orchestrator(catalogue, all_rules(), Thresholds())
        checked = 0
        for rule in all_rules():
            if catalogue.rule(rule.id).tiers != "all":
                continue
            for path in sorted(glob.glob(os.path.join(GOLDEN, rule.id, "*", "*.sh"))):
                verdict = orchestrator.check(load(os.path.dirname(path), [path]))
                got = [(f.line, f.column) for f in verdict.files[0].findings if f.rule == rule.id]
                checked += 1
                with self.subTest(case=os.path.relpath(path, GOLDEN)):
                    self.assertEqual(got, expected_positions(path))
        self.assertGreaterEqual(checked, 900)


class ComfortCorpus(unittest.TestCase):
    def test_everyday_compliant_scripts_pass_every_rule(self):  # AC13
        root = os.path.join(TESTDATA, "comfort")
        paths = sorted(glob.glob(os.path.join(root, "*.sh")))
        self.assertGreaterEqual(len(paths), 4)
        verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check(load(root, paths))
        for f in verdict.files:
            with self.subTest(file=f.path):
                self.assertEqual([(x.rule, x.line, x.column) for x in f.findings], [])
        self.assertEqual(verdict.result, "pass")

    def test_the_file_of_constructs_written_as_the_standard_describes_them(self):
        path = os.path.join(TESTDATA, "format", "constructs.sh")
        verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check(load(os.path.dirname(path), [path]))
        # a list of constructs, not a whole script: only the rules about formatting and syntax apply
        formatting = [(x.rule, x.line) for x in verdict.files[0].findings
                      if x.rule.split("-")[1] in ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")]
        self.assertEqual(formatting, [])


class ReformattedCorpus(unittest.TestCase):
    """The reference scripts reformatted with shfmt options (testdata/mangled): each must be caught by some rule."""

    # Reformatting that only rules not yet ported can see (file name -> the rules it waits for). Each entry must be
    # removed when its rules arrive; the test fails if one is still listed after a rule starts catching it.
    WAITING_FOR: dict = {}  # every reformatted variant is caught by a ported rule now

    def test_every_variant_is_flagged_or_waiting_for_a_rule_that_will_flag_it(self):
        orchestrator = Orchestrator(Catalogue.load(), all_rules(), Thresholds())
        paths = sorted(glob.glob(os.path.join(TESTDATA, "mangled", "*.sh")))
        self.assertEqual(len(paths), 24)
        for path in paths:
            name = os.path.basename(path)
            flagged = bool(orchestrator.check(load(os.path.dirname(path), [path])).files[0].findings)
            with self.subTest(file=name):
                if name in self.WAITING_FOR:
                    self.assertFalse(flagged, "a ported rule now catches this: remove it from WAITING_FOR")
                else:
                    self.assertTrue(flagged, "no rule noticed this reformatting")



class EveryFindingIsComplete(unittest.TestCase):
    """PRD section 11, AC9 and section 17: no finding may be unexplained."""

    def test_every_finding_from_every_failing_sample_has_every_field(self):
        catalogue = Catalogue.load()
        orchestrator = Orchestrator(catalogue, all_rules(), Thresholds())
        seen = 0
        for path in sorted(glob.glob(os.path.join(GOLDEN, "*", "fail", "*.sh"))):
            verdict = orchestrator.check(load(os.path.dirname(path), [path]))
            for found in verdict.files[0].findings:
                seen += 1
                with self.subTest(case=os.path.relpath(path, GOLDEN), rule=found.rule):
                    info = catalogue.rule(found.rule)
                    self.assertTrue(found.principles)
                    self.assertGreaterEqual(found.line, 1)
                    self.assertGreaterEqual(found.column, 1)
                    self.assertTrue(found.detail.strip())
                    self.assertEqual(found.reason, info.why)
                    self.assertEqual(found.fix, info.fix)
        self.assertGreaterEqual(seen, 600)  # a floor, so the loop cannot silently find nothing


if __name__ == "__main__":
    unittest.main()
