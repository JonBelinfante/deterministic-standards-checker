"""Tests for bashcheck/orchestrator.py: running the rules, joining reasons, ordering, applicability."""
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import InternalError, Orchestrator, SetupError
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile

CATALOGUE = Catalogue.load()


def fake(rule_id, findings=(), applicable=True):
    """A rule that reports what it is told, under a real rule's ID (so the catalogue has its reason and stage)."""
    class Fake(Rule):
        id = rule_id

        def check(self, source, config):
            return Outcome(applicable, list(findings))
    Fake.__name__ = "Fake" + rule_id.replace("-", "")
    return Fake()


def raising(rule_id):
    class Raiser(Rule):
        id = rule_id

        def check(self, source, config):
            raise ValueError("boom")
    return Raiser()


def check(rules, text="echo a\n", path="a.sh"):
    return Orchestrator(CATALOGUE, rules, Thresholds()).check([SourceFile(path, text.encode())])


class Joining(unittest.TestCase):
    def test_a_finding_gets_its_rules_reason_fix_and_principles(self):
        v = check([fake("BSH-QUO-001", [Finding(3, 5, "this one")])])
        f = v.files[0].findings[0]
        info = CATALOGUE.rule("QUO-001")
        self.assertEqual((f.rule, f.line, f.column, f.detail), ("BSH-QUO-001", 3, 5, "this one"))
        self.assertEqual((f.reason, f.fix), (info.why, info.fix))
        self.assertEqual([p["id"] for p in f.principles], info.principles)
        self.assertTrue(all(p["name"] for p in f.principles))
        self.assertEqual(f.result, "fail")

    def test_the_header_states_what_was_checked(self):
        v = check([fake("BSH-QUO-001")])
        self.assertEqual((v.rules_checked, v.rules_in_standard), (1, 170))
        self.assertEqual((v.standard_name, v.standard_version, v.constitution_version), ("Bash standard", 8, 1))
        self.assertEqual(v.config, Thresholds().as_dict())
        self.assertEqual(v.inputs, ["a.sh"])
        self.assertTrue(v.summary.endswith("Rules checked: 1 of 170."))

    def test_a_file_without_findings_passes(self):
        v = check([fake("BSH-QUO-001")])
        self.assertEqual((v.result, v.files[0].result), ("pass", "pass"))


class Ordering(unittest.TestCase):
    def test_findings_are_ordered_by_stage_then_line_then_column_then_rule(self):
        stage = {r: CATALOGUE.rule(r).stage for r in ("PRS-001", "FMT-001", "QUO-001")}
        self.assertLess(stage["PRS-001"], stage["FMT-001"])
        rules = [fake("BSH-QUO-001", [Finding(1, 1, "q")]),
                 fake("BSH-FMT-001", [Finding(9, 1, "f9"), Finding(2, 7, "f2b"), Finding(2, 3, "f2a")]),
                 fake("BSH-PRS-001", [Finding(50, 1, "p")])]
        got = [(f.rule, f.line, f.column) for f in check(rules).files[0].findings]
        by_stage = sorted(got, key=lambda x: (CATALOGUE.rule(x[0]).stage, x[1], x[2], x[0]))
        self.assertEqual(got, by_stage)
        self.assertEqual(got[0][0], "BSH-PRS-001")  # stage first, whatever the line

    def test_the_same_position_is_ordered_by_rule_id(self):
        rules = [fake("BSH-FMT-002", [Finding(1, 1, "b")]), fake("BSH-FMT-001", [Finding(1, 1, "a")])]
        self.assertEqual([f.rule for f in check(rules).files[0].findings], ["BSH-FMT-001", "BSH-FMT-002"])

    def test_the_order_rules_are_given_in_does_not_matter(self):
        rules = [fake("BSH-FMT-002", [Finding(1, 1, "b")]), fake("BSH-FMT-001", [Finding(1, 1, "a")]), fake("BSH-QUO-001")]
        forward, backward = check(rules), check(list(reversed(rules)))
        self.assertEqual(forward.render_json(), backward.render_json())
        self.assertEqual(forward.files[0].rules_applied, sorted(forward.files[0].rules_applied))

    def test_files_keep_the_order_they_are_given_in(self):
        o = Orchestrator(CATALOGUE, [fake("BSH-QUO-001")], Thresholds())
        v = o.check([SourceFile("a.sh", b""), SourceFile("b.sh", b"")])
        self.assertEqual([f.path for f in v.files], ["a.sh", "b.sh"])


class Applicability(unittest.TestCase):
    def test_a_rule_with_nothing_to_check_is_not_applicable_and_cannot_fail_the_file(self):
        v = check([fake("BSH-QUO-001", [Finding(1, 1, "x")], applicable=False)])
        self.assertEqual(v.files[0].rules_not_applicable, ["BSH-QUO-001"])
        self.assertEqual((v.files[0].rules_applied, v.files[0].findings), ([], []))
        self.assertEqual(v.result, "pass")

    def test_applied_and_not_applicable_are_recorded(self):
        v = check([fake("BSH-QUO-001"), fake("BSH-FMT-001", applicable=False)])
        self.assertEqual((v.files[0].rules_applied, v.files[0].rules_not_applicable), (["BSH-QUO-001"], ["BSH-FMT-001"]))

    def test_a_tier_limited_rule_is_never_run_on_a_file_with_no_tier(self):
        medium = next(r.id for r in CATALOGUE.rules if r.tiers == "medium")
        v = check([raising(medium)])  # would be an internal error if it ran
        self.assertEqual(v.files[0].rules_not_applicable, [medium])

    def test_rules_that_need_a_tree_are_not_applicable_to_a_file_that_does_not_parse(self):
        v = check(all_rules(), text="if a; then\n  :\n")
        n = v.files[0].rules_not_applicable
        for rule in ("BSH-FMT-001", "BSH-FMT-004", "BSH-QUO-001"):
            self.assertIn(rule, n)
        for rule in ("BSH-PRS-001", "BSH-PRS-002", "BSH-WSP-001"):
            self.assertIn(rule, v.files[0].rules_applied)
        self.assertEqual([f.rule for f in v.files[0].findings if f.rule == "BSH-PRS-001"], ["BSH-PRS-001"])

    def test_a_file_that_does_not_parse_fails(self):  # F4: no "cannot determine"
        self.assertEqual(check(all_rules(), text="fi\n").result, "fail")


class WhenSomethingGoesWrong(unittest.TestCase):
    def test_a_rule_that_raises_is_an_internal_error_never_a_pass(self):
        with self.assertRaisesRegex(InternalError, "BSH-QUO-001.*ValueError.*boom"):
            check([raising("BSH-QUO-001")])

    def test_the_error_names_the_file(self):
        with self.assertRaisesRegex(InternalError, "a.sh"):
            check([raising("BSH-QUO-001")])

    def test_a_rule_without_a_catalogue_entry_is_refused(self):  # F10
        with self.assertRaisesRegex(SetupError, "no catalogue entry"):
            Orchestrator(CATALOGUE, [fake("BSH-ZZZ-999")], Thresholds())

    def test_the_same_rule_twice_is_refused(self):
        with self.assertRaisesRegex(SetupError, "twice"):
            Orchestrator(CATALOGUE, [fake("BSH-QUO-001"), fake("BSH-QUO-001")], Thresholds())


class Thresholds_(unittest.TestCase):
    def test_rules_are_given_the_configured_thresholds(self):
        seen = []

        class Spy(Rule):
            id = "BSH-QUO-001"

            def check(self, source, config):
                seen.append(config.max_line_length)
                return Outcome(True)

        Orchestrator(CATALOGUE, [Spy()], Thresholds(max_line_length=77)).check([SourceFile("a.sh", b"")])
        self.assertEqual(seen, [77])


if __name__ == "__main__":
    unittest.main()
