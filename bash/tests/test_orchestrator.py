# python-kind: test
"""Tests for bashcheck/orchestrator.py.

Tests for bashcheck/orchestrator.py: running the rules, joining reasons,
ordering, applicability.
"""
import json
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import LayoutLimits, Thresholds
from bashcheck.orchestrator import Orchestrator, SetupError
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile

CATALOGUE = Catalogue.load()


def fake(full_id, findings=(), applicable=True):
    """Make a rule that reports what it is told.

    A rule that reports what it is told, under a real rule's ID (so the
    catalogue has its reason and stage).

    Args:
        full_id: The real rule ID.
        findings: What it reports.
        applicable: Whether it applies.

    Returns:
        The rule class.
    """

    class Fake(Rule):
        rule_id = full_id

        def check(self, source, config):
            return Outcome(applicable, list(findings))

    Fake.__name__ = "Fake" + full_id.replace("-", "")
    return Fake()


def raising(full_id):
    """Make a rule that raises an error.

    Args:
        full_id: The real rule ID.

    Returns:
        The rule class.
    """

    class Raiser(Rule):
        rule_id = full_id

        def check(self, source, config):
            raise ValueError("boom")

    return Raiser()


def check(rules, text="echo a\n", path="a.sh"):
    """Run rules on one script through the orchestrator.

    Args:
        rules: The rules.
        text: The script.
        path: The name of the file.

    Returns:
        The verdict.
    """
    return Orchestrator(CATALOGUE, rules, Thresholds()).check(
        [SourceFile(path, text.encode())]
    )


class Joining(unittest.TestCase):
    def test_a_finding_gets_its_rules_reason_fix_and_principles(self):
        verdict = check([fake("BSH-QUO-001", [Finding(3, 5, "this one")])])
        finding = verdict.files[0].findings[0]
        info = CATALOGUE.rule("QUO-001")
        self.assertEqual(
            (finding.rule, finding.line, finding.column, finding.detail),
            ("BSH-QUO-001", 3, 5, "this one"),
        )
        self.assertEqual((finding.reason, finding.fix), (info.why, info.fix))
        self.assertEqual(
            [principle["id"] for principle in finding.principles],
            info.principles,
        )
        self.assertTrue(
            all(principle["name"] for principle in finding.principles)
        )
        self.assertEqual(finding.result, "fail")

    def test_the_header_states_what_was_checked(self):
        verdict = check([fake("BSH-QUO-001")])
        self.assertEqual(
            (verdict.rules_checked, verdict.rules_in_standard), (1, 177)
        )
        self.assertEqual(
            (
                verdict.identity.standard_name,
                verdict.identity.standard_version,
                verdict.identity.constitution_version,
            ),
            ("Bash standard", 9, 1),
        )
        self.assertEqual(verdict.config, Thresholds().as_dict())
        self.assertEqual(verdict.inputs, ["a.sh"])
        self.assertTrue(verdict.summary.endswith("Rules checked: 1 of 177."))

    def test_a_file_without_findings_passes(self):
        verdict = check([fake("BSH-QUO-001")])
        self.assertEqual(
            (verdict.result, verdict.files[0].result), ("pass", "pass")
        )


class Ordering(unittest.TestCase):
    def test_findings_are_ordered_by_stage_then_line_then_column_then_rule(
        self,
    ):
        stage = {
            rule: CATALOGUE.rule(rule).stage
            for rule in ("PRS-001", "FMT-001", "QUO-001")
        }
        self.assertLess(stage["PRS-001"], stage["FMT-001"])
        rules = [
            fake("BSH-QUO-001", [Finding(1, 1, "q")]),
            fake(
                "BSH-FMT-001",
                [
                    Finding(9, 1, "f9"),
                    Finding(2, 7, "f2b"),
                    Finding(2, 3, "f2a"),
                ],
            ),
            fake("BSH-PRS-001", [Finding(50, 1, "p")]),
        ]
        got = [
            (finding.rule, finding.line, finding.column)
            for finding in check(rules).files[0].findings
        ]
        by_stage = sorted(
            got,
            key=lambda found: (
                CATALOGUE.rule(found[0]).stage,
                found[1],
                found[2],
                found[0],
            ),
        )
        self.assertEqual(got, by_stage)
        self.assertEqual(
            got[0][0], "BSH-PRS-001"
        )  # stage first, whatever the line

    def test_the_same_position_is_ordered_by_rule_id(self):
        rules = [
            fake("BSH-FMT-002", [Finding(1, 1, "b")]),
            fake("BSH-FMT-001", [Finding(1, 1, "a")]),
        ]
        self.assertEqual(
            [finding.rule for finding in check(rules).files[0].findings],
            ["BSH-FMT-001", "BSH-FMT-002"],
        )

    def test_the_order_rules_are_given_in_does_not_matter(self):
        rules = [
            fake("BSH-FMT-002", [Finding(1, 1, "b")]),
            fake("BSH-FMT-001", [Finding(1, 1, "a")]),
            fake("BSH-QUO-001"),
        ]
        forward, backward = check(rules), check(list(reversed(rules)))
        self.assertEqual(forward.render_json(), backward.render_json())
        self.assertEqual(
            forward.files[0].rules_applied,
            sorted(forward.files[0].rules_applied),
        )

    def test_files_keep_the_order_they_are_given_in(self):
        orchestrator = Orchestrator(
            CATALOGUE, [fake("BSH-QUO-001")], Thresholds()
        )
        verdict = orchestrator.check(
            [SourceFile("a.sh", b""), SourceFile("b.sh", b"")]
        )
        self.assertEqual(
            [checked.path for checked in verdict.files], ["a.sh", "b.sh"]
        )


class Applicability(unittest.TestCase):
    def test_a_rule_with_nothing_to_check_is_not_applicable(self):
        """Check a rule with nothing to check is not applicable.

        Check that a rule with nothing to check is not applicable and
        cannot fail the file.
        """
        verdict = check(
            [fake("BSH-QUO-001", [Finding(1, 1, "x")], applicable=False)]
        )
        self.assertEqual(
            verdict.files[0].rules_not_applicable, ["BSH-QUO-001"]
        )
        self.assertEqual(
            (verdict.files[0].rules_applied, verdict.files[0].findings),
            ([], []),
        )
        self.assertEqual(verdict.result, "pass")

    def test_applied_and_not_applicable_are_recorded(self):
        verdict = check(
            [fake("BSH-QUO-001"), fake("BSH-FMT-001", applicable=False)]
        )
        self.assertEqual(
            (
                verdict.files[0].rules_applied,
                verdict.files[0].rules_not_applicable,
            ),
            (["BSH-QUO-001"], ["BSH-FMT-001"]),
        )

    def test_a_tier_limited_rule_is_never_run_on_a_file_with_no_tier(self):
        medium = next(
            rule.id for rule in CATALOGUE.rules if rule.tiers == "medium"
        )
        verdict = check(
            [raising(medium)]
        )  # would be an internal error if it ran
        self.assertEqual(verdict.files[0].rules_not_applicable, [medium])

    def test_tree_rules_are_not_applicable_to_a_file_that_does_not_parse(self):
        """Check tree rules are not applicable to a file that does not.

        Check that rules that need a tree are not applicable to a file
        that does not parse.
        """
        verdict = check(all_rules(), text="if a; then\n  :\n")
        skipped = verdict.files[0].rules_not_applicable
        for rule in ("BSH-FMT-001", "BSH-FMT-004", "BSH-QUO-001"):
            self.assertIn(rule, skipped)
        for rule in ("BSH-PRS-001", "BSH-PRS-002", "BSH-WSP-001"):
            self.assertIn(rule, verdict.files[0].rules_applied)
        self.assertEqual(
            [
                finding.rule
                for finding in verdict.files[0].findings
                if finding.rule == "BSH-PRS-001"
            ],
            ["BSH-PRS-001"],
        )

    def test_a_file_that_does_not_parse_fails(
        self,
    ):  # F4: no "cannot determine"
        self.assertEqual(check(all_rules(), text="fi\n").result, "fail")


class WhenSomethingGoesWrong(unittest.TestCase):
    def test_a_rule_that_raises_is_recorded_and_never_read_as_a_pass(self):
        verdict = check([raising("BSH-QUO-001")])
        self.assertEqual(verdict.result, "incomplete")
        self.assertTrue(verdict.incomplete)
        failure = verdict.files[0].rule_failures[0]
        self.assertEqual(failure.rule, "BSH-QUO-001")
        self.assertEqual(failure.error, "ValueError: boom")
        self.assertRegex(failure.where, r"^test_orchestrator\.py:\d+$")

    def test_the_other_rules_still_run_and_their_findings_are_kept(self):
        found = Finding(1, 1, "x")
        verdict = check(
            [raising("BSH-QUO-001"), fake("BSH-QUO-002", [found])]
        )
        judged = verdict.files[0]
        rules = [item.rule for item in judged.findings]
        self.assertEqual(rules, ["BSH-QUO-002"])
        self.assertEqual(judged.result, "fail")
        self.assertEqual(verdict.result, "incomplete")
        self.assertNotIn("BSH-QUO-001", judged.rules_applied)

    def test_the_failure_is_named_in_both_forms(self):
        verdict = check([raising("BSH-QUO-001")])
        text = verdict.render_text()
        self.assertIn("a.sh: NO VERDICT.", text)
        self.assertIn("rule BSH-QUO-001 failed (ValueError: boom, at ", text)
        self.assertNotIn("conforms", text)
        data = json.loads(verdict.render_json())
        self.assertEqual(data["result"], "incomplete")
        self.assertEqual(
            data["files"][0]["ruleFailures"][0]["rule"], "BSH-QUO-001"
        )
        self.assertIn("No verdict", data["summary"])

    def test_a_run_without_a_failure_has_no_failure_field(self):
        verdict = check([fake("BSH-QUO-001")])
        self.assertNotIn("ruleFailures", verdict.files[0].to_dict())
        self.assertFalse(verdict.incomplete)

    def test_the_output_is_the_same_every_time(self):
        first = check([raising("BSH-QUO-001")]).render_json()
        second = check([raising("BSH-QUO-001")]).render_json()
        self.assertEqual(first, second)

    def test_the_failures_of_several_files_are_all_named(self):
        verdict = Orchestrator(
            CATALOGUE, [raising("BSH-QUO-001")], Thresholds()
        ).check([SourceFile("a.sh", b"a\n"), SourceFile("b.sh", b"b\n")])
        self.assertIn("2 files", verdict.summary)
        self.assertIn("b.sh: NO VERDICT.", verdict.render_text())

    def test_a_rule_without_a_catalogue_entry_is_refused(self):  # F10
        with self.assertRaisesRegex(SetupError, "no catalogue entry"):
            Orchestrator(CATALOGUE, [fake("BSH-ZZZ-999")], Thresholds())

    def test_the_same_rule_twice_is_refused(self):
        with self.assertRaisesRegex(SetupError, "twice"):
            Orchestrator(
                CATALOGUE,
                [fake("BSH-QUO-001"), fake("BSH-QUO-001")],
                Thresholds(),
            )


class RulesGetTheConfiguredThresholds(unittest.TestCase):
    def test_rules_are_given_the_configured_thresholds(self):
        seen = []

        class Spy(Rule):
            rule_id = "BSH-QUO-001"

            def check(self, source, config):
                seen.append(config.layout.max_line_length)
                return Outcome(True)

        Orchestrator(
            CATALOGUE,
            [Spy()],
            Thresholds(layout=LayoutLimits(max_line_length=77)),
        ).check([SourceFile("a.sh", b"")])
        self.assertEqual(seen, [77])
