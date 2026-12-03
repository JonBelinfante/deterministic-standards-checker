# python-kind: library
"""The orchestrator: runs the rules over the files and builds the verdict.

It is the only place that knows both what a rule found (bashcheck.rules)
and why it matters (bashcheck.catalogue). It does no I/O.

    for each file, for each rule in ID order:
        a tier-limited rule on a file with no matching tier  -> not applicable
        rule.check(...)                                      -> an Outcome
        not applicable                                       -> not applicable
        findings are joined with the rule's reason, fix and principles
    findings are ordered by stage, line, column, rule ID
"""
from __future__ import annotations

__all__ = ["InternalError", "Orchestrator", "SetupError"]

from typing import Callable

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.deadline import Deadline, TimeLimitExceeded
from bashcheck.rules.base import Finding as RuleFinding
from bashcheck.rules.base import Rule
from bashcheck.sources import SourceFile
from bashcheck.tier import tier_of
from bashcheck.verdict import (
    CLEAN,
    FINDINGS,
    NO_TREE,
    NOT_APPLICABLE,
    NOTHING_TO_CHECK,
    OUTSIDE_TIER,
    FileVerdict,
    Finding,
    RuleRecord,
    Verdict,
)
import bashcheck.version as version


class SetupError(Exception):
    """The rule set is not valid: a rule without a catalogue entry, or the same ID twice."""


class InternalError(Exception):
    """A rule failed to finish. It is never turned into a pass (PRD F4): the caller reports it."""


class Orchestrator:
    def __init__(
        self,
        catalogue: Catalogue,
        rules: list[Rule],
        config: Thresholds,
        new_deadline: Callable[[], Deadline] = Deadline,
    ) -> None:
        self.catalogue = catalogue
        self.config = config
        self.new_deadline = (
            new_deadline  # one per file; tests give it a clock they control
        )
        self.rules = sorted(rules, key=lambda rule: rule.id)
        for index, rule in enumerate(self.rules):
            if not catalogue.has(rule.id):
                raise SetupError(f"rule {rule.id} has no catalogue entry")
            if index and self.rules[index - 1].id == rule.id:
                raise SetupError(f"rule {rule.id} is registered twice")

    def check(self, sources: list[SourceFile]) -> Verdict:
        """Check each source. They must already be sorted by path (sources.load does this)."""
        cat = self.catalogue
        verdict = Verdict(
            checker=version.NAME,
            checker_version=version.VERSION,
            standard_name=cat.standard_name,
            standard_version=cat.standard_version,
            constitution_version=cat.constitution_version,
            parser_name=version.PARSER_NAME,
            parser_version=version.PARSER_VERSION,
            config=self.config.as_dict(),
            rules_in_standard=len(cat.rules),
            rules_checked=len(self.rules),
            catalogue_sha256=cat.sha256,
        )
        verdict.files = [self._check_file(source) for source in sources]
        verdict.finalise()
        return verdict

    def _check_file(self, source: SourceFile) -> FileVerdict:
        deadline = self.new_deadline()
        source.checkpoint = deadline.check
        try:
            return self._check_rules(source, deadline)
        except TimeLimitExceeded as error:
            raise InternalError(f"{source.path} {error}") from error

    def _check_rules(
        self, source: SourceFile, deadline: Deadline
    ) -> FileVerdict:
        tier = tier_of(
            source, self.config.max_small_lines, self.config.max_medium_lines
        )
        file = FileVerdict(
            path=source.path,
            tier=tier,
            sha256=source.sha256,
            size=len(source.raw),
            parsed=source.outline is not None,
        )
        staged: list[tuple[int, Finding]] = []
        for rule in self.rules:
            deadline.check()
            staged += self._judge(rule, source, tier, file)
        staged.sort(
            key=lambda item: (
                item[0],
                item[1].line,
                item[1].column,
                item[1].rule,
            )
        )
        file.findings = [finding for _, finding in staged]
        return file

    def _judge(
        self, rule, source: SourceFile, tier: str, file: FileVerdict
    ) -> list:
        """Run one rule if it applies to the tier, record what happened, and return its findings with their stage."""
        info = self.catalogue.rule(rule.id)
        if not self._applies_to_tier(info.tiers, tier):
            file.rules_not_applicable.append(rule.id)
            file.rule_records.append(
                RuleRecord(rule.id, info.stage, NOT_APPLICABLE, OUTSIDE_TIER)
            )
            return []
        outcome = self._run(rule, source)
        if not outcome.applicable:
            file.rules_not_applicable.append(rule.id)
            reason = NO_TREE if source.outline is None else NOTHING_TO_CHECK
            file.rule_records.append(
                RuleRecord(rule.id, info.stage, NOT_APPLICABLE, reason)
            )
            return []
        file.rules_applied.append(rule.id)
        file.rule_records.append(
            RuleRecord(
                rule.id,
                info.stage,
                FINDINGS if outcome.findings else CLEAN,
                at=[(found.line, found.column) for found in outcome.findings],
            )
        )
        return [
            (info.stage, self._finding(rule, found))
            for found in outcome.findings
        ]

    def _run(self, rule: Rule, source: SourceFile):
        try:
            return rule.check(source, self.config)
        except TimeLimitExceeded:
            raise  # not a defect in the rule: the file is too big for the time allowed
        except (
            Exception
        ) as error:  # a defect in one rule must never be read as a pass
            raise InternalError(
                f"rule {rule.id} failed on {source.path}: "
                f"{type(error).__name__}: {error}"
            ) from error

    def _finding(self, rule: Rule, found: RuleFinding) -> Finding:
        info = self.catalogue.rule(rule.id)
        principles = [
            {
                "id": principle,
                "name": self.catalogue.principles[principle].name,
            }
            for principle in info.principles
        ]
        return Finding(
            rule=info.id,
            principles=principles,
            line=found.line,
            column=found.column,
            detail=found.detail,
            reason=info.why,
            fix=info.fix,
        )

    @staticmethod
    def _applies_to_tier(scope: str, tier: str | None) -> bool:
        """A rule for every tier always applies. A tier-limited rule never
        applies to a file with no tier (a library, or a file that does
        not parse): there is nothing to measure (decision 002).
        """
        if scope == "all":
            return True
        order = ("small", "medium", "large")
        return tier in order and order.index(tier) >= order.index(scope)
