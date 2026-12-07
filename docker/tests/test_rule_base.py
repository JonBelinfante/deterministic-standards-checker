# python-kind: test
"""The rule bases (P2-3; design 4.2 and 4.9).

Each hook, its guards and its applicability, with a fake rule of each
kind.
"""
import unittest

from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    Rule,
    RunRule,
    StageRule,
    TreeRule,
)
from dockerfilecheck.sources import SourceFile, parsed


def _source(text):
    tree, error = parsed(text.encode())
    return SourceFile("a.Dockerfile", text.encode(), tree, error)


class _Bytes(Rule):
    rule_id = "DKF-TEST-001"

    def check_source(self, source):
        """Judge the file against DKF-TEST-001.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, [Finding(1, 1, "x")])


class _Whole(TreeRule):
    rule_id = "DKF-TEST-002"

    def check_tree(self, dockerfile, source):
        """Judge the file against DKF-TEST-002.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(
            True, [Finding(1, 1, f"{len(dockerfile.stages)} stages")]
        )


class _EachStage(StageRule):
    rule_id = "DKF-TEST-003"

    def check_stage(self, stage, dockerfile, source):
        """Judge one stage against DKF-TEST-003.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(
            True,
            [Finding(stage.from_instruction.line, 1, f"stage {stage.index}")],
        )


class _FinalStage(_EachStage):
    final_only = True


class _Runs(InstructionRule):
    rule_id = "DKF-TEST-004"
    keyword = "RUN"

    def check_instruction(self, instruction, stage, dockerfile, source):
        """Judge one instruction against DKF-TEST-004.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(
            True, [Finding(instruction.line, 1, f"run in {stage.index}")]
        )


class _Several(InstructionRule):
    rule_id = "DKF-TEST-005"
    keyword = ("ARG", "ENV")
    include_preamble = True

    def check_instruction(self, instruction, stage, dockerfile, source):
        """Judge one instruction against DKF-TEST-005.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(
            True,
            [
                Finding(
                    instruction.line,
                    1,
                    instruction.name + ("" if stage else " before FROM"),
                )
            ],
        )


class _Shell(RunRule):
    rule_id = "DKF-TEST-006"

    def check_run(self, instruction, stage, dockerfile, source):
        """Judge one instruction against DKF-TEST-006.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, [Finding(instruction.line, 1, "judged")])


TWO = "ARG A\nFROM a AS one\nRUN x\nFROM b\nRUN y\nENV K=1\n"


class TheBytesRule(unittest.TestCase):
    def test_it_sees_the_source_even_when_the_file_does_not_parse(self):
        self.assertEqual(len(_Bytes().check(_source("RUM x\n")).findings), 1)

    def test_the_short_id_and_the_name(self):
        self.assertEqual(_Bytes().short_id, "TEST-001")
        self.assertIn("DKF-TEST-001", repr(_Bytes()))

    def test_a_base_without_a_hook_refuses(self):
        class Bare(InstructionRule):
            keyword = "RUN"

        for cls in (Rule, TreeRule, StageRule, Bare, RunRule):
            with self.subTest(cls=cls.__name__), self.assertRaises(TypeError):
                cls().check(_source("FROM a\nRUN x\n"))

    def test_an_abstract_hook_itself_gives_nothing(self):
        for hook, arguments in (
            (Rule.check_source, 1),
            (TreeRule.check_tree, 2),
            (StageRule.check_stage, 3),
            (InstructionRule.check_instruction, 4),
            (RunRule.check_run, 4),
        ):
            with self.subTest(hook=hook.__qualname__):
                self.assertIsNone(hook(_Bytes(), *[None] * arguments))


class TheTreeRules(unittest.TestCase):
    def test_a_tree_rule_is_not_applicable_when_the_file_does_not_parse(self):
        self.assertEqual(_Whole().check(_source("RUM x\n")), Outcome())

    def test_a_tree_rule_sees_the_tree(self):
        self.assertEqual(
            _Whole().check(_source(TWO)).findings[0].detail, "2 stages"
        )

    def test_a_stage_rule_runs_on_every_stage(self):
        outcome = _EachStage().check(_source(TWO))
        self.assertEqual(
            [finding.detail for finding in outcome.findings],
            ["stage 0", "stage 1"],
        )
        self.assertTrue(outcome.applicable)

    def test_a_final_only_rule_runs_on_the_last_stage_only(self):
        self.assertEqual(
            [
                finding.detail
                for finding in _FinalStage().check(_source(TWO)).findings
            ],
            ["stage 1"],
        )

    def test_a_stage_rule_is_not_applicable_to_a_file_with_no_stage(self):
        self.assertFalse(_EachStage().check(_source("ARG A\n")).applicable)


class TheInstructionRules(unittest.TestCase):
    def test_it_judges_each_instruction_of_its_keyword_in_each_stage(self):
        outcome = _Runs().check(_source(TWO))
        self.assertEqual(
            [(finding.line, finding.detail) for finding in outcome.findings],
            [(3, "run in 0"), (5, "run in 1")],
        )

    def test_it_is_not_applicable_when_the_file_has_no_such_instruction(self):
        self.assertEqual(_Runs().check(_source("FROM a\nUSER u\n")), Outcome())

    def test_it_is_not_applicable_to_a_file_that_does_not_parse(self):
        self.assertEqual(_Runs().check(_source("RUM x\n")), Outcome())

    def test_a_keyword_may_be_several_and_the_preamble_may_be_included(self):
        outcome = _Several().check(_source(TWO))
        self.assertEqual(
            [finding.detail for finding in outcome.findings],
            ["ARG before FROM", "ENV"],
        )

    def test_the_preamble_counts_for_applicability(self):
        self.assertTrue(
            _Several().check(_source("ARG A\nFROM a\n")).applicable
        )
        self.assertFalse(_Several().check(_source("FROM a\n")).applicable)

    def test_the_preamble_is_not_judged_unless_asked(self):
        self.assertFalse(_Runs().check(_source("RUN x\nFROM a\n")).applicable)


class TheRunRule(unittest.TestCase):
    def test_a_run_under_the_default_shell_is_judged(self):
        self.assertEqual(
            len(_Shell().check(_source("FROM a\nRUN x\n")).findings), 1
        )

    def test_a_run_under_bash_is_judged(self):
        text = 'FROM a\nSHELL ["/bin/bash", "-o", "pipefail", "-c"]\nRUN x\n'
        self.assertEqual(len(_Shell().check(_source(text)).findings), 1)

    def test_a_run_under_another_shell_is_not_applicable(self):
        text = 'FROM a\nSHELL ["pwsh", "-Command"]\nRUN x\n'
        self.assertEqual(_Shell().check(_source(text)), Outcome())

    def test_the_shell_of_a_base_stage_carries_over(self):
        text = 'FROM a AS one\nSHELL ["pwsh", "-Command"]\nFROM one\nRUN x\n'
        self.assertFalse(_Shell().check(_source(text)).applicable)

    def test_a_run_before_the_first_from_is_not_judged(self):
        self.assertFalse(_Shell().check(_source("RUN x\nFROM a\n")).applicable)
