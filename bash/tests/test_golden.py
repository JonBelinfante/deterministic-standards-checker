# python-kind: test
"""Test that every rule passes its golden cases (gate G2).

Gate G2: every rule passes its golden cases (PRD AC6), and the comfort
corpus passes in full (AC13).

The cases are in testdata/golden/BSH-<ID>/pass|fail/*.sh. Each has a
.expected file listing the `line:col` of that rule's findings; a passing
case has none.
"""
from __future__ import annotations
import glob
from pathlib import Path
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile, load
from tests.helpers import TESTDATA

GOLDEN = str(Path(TESTDATA, "golden"))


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


# Reformatting that only rules not yet ported can see (file name ->
# the rules it waits for). Each entry must be removed when its rules
# arrive; the test fails if one is still listed after a rule starts
# catching it.
# every reformatted variant is caught by a ported rule now
WAITING_FOR: dict[str, str] = {}


def golden_cases():
    """Walk the golden cases of every rule.

    Yields:
        The rule and the path of each case.
    """
    for rule in all_rules():
        for kind in ("pass", "fail"):
            for path in sorted(
                glob.glob(str(Path(GOLDEN, rule.rule_id, kind, "*.sh")))
            ):
                yield rule, path


class EveryRuleHasPassAndFailCases(unittest.TestCase):
    def test_at_least_one_of_each(self):  # AC6
        for rule in all_rules():
            for kind in ("pass", "fail"):
                cases = glob.glob(
                    str(Path(GOLDEN, rule.rule_id, kind, "*.sh"))
                )
                with self.subTest(rule=rule.rule_id, kind=kind):
                    self.assertTrue(
                        cases,
                        f"{rule.rule_id} has no {kind} case in "
                        "testdata/golden",
                    )

    def test_a_pass_case_has_no_findings_recorded_and_a_fail_case_has_some(
        self,
    ):
        for path in glob.glob(str(Path(GOLDEN, "*", "pass", "*.sh"))):
            self.assertEqual(expected_positions(path), [], path)
        for path in glob.glob(str(Path(GOLDEN, "*", "fail", "*.sh"))):
            self.assertTrue(expected_positions(path), path)


class EveryCaseGivesTheRecordedResult(unittest.TestCase):
    def test_each_rule_on_each_of_its_cases(self):
        total = 0
        for rule, path in golden_cases():
            total += 1
            with open(path, "rb") as handle:
                source = SourceFile(Path(path).name, handle.read())
            got = [
                (finding.line, finding.column)
                for finding in rule.check(source, Thresholds()).findings
            ]
            with self.subTest(
                rule=rule.rule_id, case=str(Path(path).relative_to(GOLDEN))
            ):
                self.assertEqual(got, expected_positions(path))
        self.assertGreaterEqual(
            total, 50
        )  # a floor, so no case is silently skipped

    def test_the_whole_run_gives_the_same_result_for_a_rule_as_the_rule_alone(
        self,
    ):
        # the orchestrator adds ordering and reasons, never findings of
        # its own
        orchestrator = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        )
        for path in sorted(
            glob.glob(str(Path(GOLDEN, "BSH-QUO-001", "fail", "*.sh")))
        ):
            verdict = orchestrator.check(load(str(Path(path).parent), [path]))
            got = [
                (finding.line, finding.column)
                for finding in verdict.files[0].findings
                if finding.rule == "BSH-QUO-001"
            ]
            with self.subTest(case=Path(path).name):
                self.assertEqual(got, expected_positions(path))


class ComfortCorpus(unittest.TestCase):
    def test_everyday_compliant_scripts_pass_every_rule(self):  # AC13
        root = str(Path(TESTDATA, "comfort"))
        paths = sorted(glob.glob(str(Path(root, "*.sh"))))
        self.assertGreaterEqual(len(paths), 4)
        verdict = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        ).check(load(root, paths))
        for checked in verdict.files:
            with self.subTest(file=checked.path):
                self.assertEqual(
                    [
                        (finding.rule, finding.line, finding.column)
                        for finding in checked.findings
                    ],
                    [],
                )
        self.assertEqual(verdict.result, "pass")

    def test_the_file_of_constructs_written_as_the_standard_describes_them(
        self,
    ):
        path = str(Path(TESTDATA, "format", "constructs.sh"))
        verdict = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        ).check(load(str(Path(path).parent), [path]))
        # a list of constructs, not a whole script: only the rules about
        # formatting and syntax apply
        formatting = [
            (finding.rule, finding.line)
            for finding in verdict.files[0].findings
            if finding.rule.split("-")[1]
            in ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")
        ]
        self.assertEqual(formatting, [])


class ReformattedCorpus(unittest.TestCase):
    """Check that every reformatted reference script is caught.

    The reference scripts reformatted with shfmt options
    (testdata/mangled): each must be caught by some rule.
    """

    def test_every_variant_is_flagged_or_waiting_for_a_rule_that_will_flag_it(
        self,
    ):
        orchestrator = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        )
        paths = sorted(glob.glob(str(Path(TESTDATA, "mangled", "*.sh"))))
        self.assertEqual(len(paths), 24)
        for path in paths:
            name = Path(path).name
            flagged = bool(
                orchestrator.check(load(str(Path(path).parent), [path]))
                .files[0]
                .findings
            )
            with self.subTest(file=name):
                if name in WAITING_FOR:
                    self.assertFalse(
                        flagged,
                        "a ported rule now catches this: remove "
                        "it from WAITING_FOR",
                    )
                else:
                    self.assertTrue(
                        flagged, "no rule noticed this reformatting"
                    )


# the whole-checker runs below are the slowest tests: each is split in
# four classes, so the traced coverage run
SHARDS = 4
#             (tools/traced.py) can give them to different workers


class _WholeRunAgreesMixin:
    """Run the samples of every all-tier rule through the whole checker.

    Every pass and fail sample of every rule that applies to all tiers,
    through the whole checker. A rule limited to the medium or large
    tier is left out: its samples are fragments too small to select that
    tier (see docs/design/bash-checker-test-strategy.md). This class
    runs the rules whose place in the list leaves `shard` when divided
    by 4.
    """

    shard = 0

    def test_the_whole_run_agrees_with_every_rule_for_a_rule_of_every_tier(
        self,
    ):
        catalogue = Catalogue.load()
        orchestrator = Orchestrator(catalogue, all_rules(), Thresholds())
        checked = 0
        for number, rule in enumerate(all_rules()):
            if (
                number % SHARDS != self.shard
                or catalogue.rule(rule.rule_id).tiers != "all"
            ):
                continue
            for path in sorted(
                glob.glob(str(Path(GOLDEN, rule.rule_id, "*", "*.sh")))
            ):
                verdict = orchestrator.check(
                    load(str(Path(path).parent), [path])
                )
                got = [
                    (finding.line, finding.column)
                    for finding in verdict.files[0].findings
                    if finding.rule == rule.rule_id
                ]
                checked += 1
                with self.subTest(case=str(Path(path).relative_to(GOLDEN))):
                    self.assertEqual(got, expected_positions(path))
        self.assertGreater(checked, 0)


class TheWholeRunAgreesPartOne(_WholeRunAgreesMixin, unittest.TestCase):
    shard = 0


class TheWholeRunAgreesPartTwo(_WholeRunAgreesMixin, unittest.TestCase):
    shard = 1


class TheWholeRunAgreesPartThree(_WholeRunAgreesMixin, unittest.TestCase):
    shard = 2


class TheWholeRunAgreesPartFour(_WholeRunAgreesMixin, unittest.TestCase):
    shard = 3


class TheWholeRunIsGivenEverySample(unittest.TestCase):
    def test_the_parts_leave_no_sample_out(self):
        catalogue = Catalogue.load()
        samples = sum(
            len(glob.glob(str(Path(GOLDEN, rule.rule_id, "*", "*.sh"))))
            for rule in all_rules()
            if catalogue.rule(rule.rule_id).tiers == "all"
        )
        self.assertGreaterEqual(
            samples, 900
        )  # a floor, so no case is silently skipped
        self.assertEqual(
            [cls.shard for cls in _WholeRunAgreesMixin.__subclasses__()],
            list(range(SHARDS)),
        )


class _FindingsAreCompleteMixin:
    """Check that no finding may be unexplained.

    PRD section 11, AC9 and section 17: no finding may be unexplained.
    This class takes the failing samples whose place in the list leaves
    `shard` when divided by 4.
    """

    shard = 0

    def test_every_finding_from_every_failing_sample_has_every_field(self):
        catalogue = Catalogue.load()
        orchestrator = Orchestrator(catalogue, all_rules(), Thresholds())
        seen = 0
        for number, path in enumerate(
            sorted(glob.glob(str(Path(GOLDEN, "*", "fail", "*.sh"))))
        ):
            if number % SHARDS != self.shard:
                continue
            verdict = orchestrator.check(load(str(Path(path).parent), [path]))
            for found in verdict.files[0].findings:
                seen += 1
                with self.subTest(
                    case=str(Path(path).relative_to(GOLDEN)), rule=found.rule
                ):
                    info = catalogue.rule(found.rule)
                    self.assertTrue(found.principles)
                    self.assertGreaterEqual(found.line, 1)
                    self.assertGreaterEqual(found.column, 1)
                    self.assertTrue(found.detail.strip())
                    self.assertEqual(found.reason, info.why)
                    self.assertEqual(found.fix, info.fix)
        self.assertGreater(seen, 0)


class EveryFindingIsCompletePartOne(
    _FindingsAreCompleteMixin, unittest.TestCase
):
    shard = 0


class EveryFindingIsCompletePartTwo(
    _FindingsAreCompleteMixin, unittest.TestCase
):
    shard = 1


class EveryFindingIsCompletePartThree(
    _FindingsAreCompleteMixin, unittest.TestCase
):
    shard = 2


class EveryFindingIsCompletePartFour(
    _FindingsAreCompleteMixin, unittest.TestCase
):
    shard = 3


class EveryFailingSampleIsGivenToTheParts(unittest.TestCase):
    def test_the_parts_leave_no_sample_out(self):
        samples = glob.glob(str(Path(GOLDEN, "*", "fail", "*.sh")))
        self.assertGreaterEqual(
            len(samples), 500
        )  # a floor, so no case is silently skipped
        self.assertEqual(
            [cls.shard for cls in _FindingsAreCompleteMixin.__subclasses__()],
            list(range(SHARDS)),
        )
