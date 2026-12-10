# python-kind: library
"""The orchestrator: runs the rules over the files for the verdict.

It is the only place that knows both what a rule found (bashcheck.rules)
and why it matters (bashcheck.catalogue). It does no I/O.

The steps are these:
    for each file, for each rule in ID order:
        a tier-limited rule on a file with no matching tier: not
            applicable
        rule.check(...): an Outcome
        not applicable: not applicable
        findings are joined with the rule's reason, fix and principles
    findings are ordered by stage, line, column, rule ID
"""
from __future__ import annotations

__all__ = ["InternalError", "Orchestrator", "SetupError"]

from pathlib import PurePath
import traceback
from typing import Callable

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.deadline import Deadline, TimeLimitError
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
    FileFacts,
    FileVerdict,
    Finding,
    Identity,
    RuleFailure,
    RuleRecord,
    Verdict,
)
import bashcheck.version as version


class SetupError(Exception):
    """The rule set is not valid."""


class RuleFailedError(Exception):
    """A rule raised an error; `_judge` records it (decision 028).

    Attributes:
        failure: What failed.
    """

    def __init__(self, failure: RuleFailure) -> None:
        """Keep what failed.

        Args:
            failure: What failed.
        """
        super().__init__(failure.sentence())
        self.failure = failure


class InternalError(Exception):
    """The run cannot give a verdict: a file took too long.

    It is never turned into a pass (PRD F4): the caller reports it. A
    rule that fails is not this: the run goes on and the failure is
    recorded in the verdict (decision 028).
    """


def _raised_at(error: Exception) -> str:
    """Say where an error was raised.

    Args:
        error: The error.

    Returns:
        The module and line, for example `err.py:241`.
    """
    last = traceback.extract_tb(error.__traceback__)[-1]
    return f"{PurePath(last.filename).name}:{last.lineno}"


def _applies_to_tier(scope: str, tier: str | None) -> bool:
    """Say whether a rule applies to a file of a tier.

    A rule for every tier always applies. A tier-limited rule never
    applies to a file with no tier (a library, or a file that does not
    parse): there is nothing to measure (decision 002).

    Args:
        scope: The tiers the rule applies to.
        tier: The tier of the file, or None.

    Returns:
        True if it applies.
    """
    if scope == "all":
        return True
    order = ("small", "medium", "large")
    return tier in order and order.index(tier) >= order.index(scope)


def _set_aside(
    file: FileVerdict, rule_id: str, stage: int, reason: str
) -> list[tuple[int, Finding]]:
    file.rules_not_applicable.append(rule_id)
    file.rule_records.append(
        RuleRecord(rule_id, stage, NOT_APPLICABLE, reason)
    )
    return []


class Orchestrator:
    """Runs the rules over files and builds the verdict.

    Attributes:
        catalogue: The rule catalogue.
        config: The thresholds.
        new_deadline: Makes the deadline of one file.
        rules: The rules, in ID order.
    """

    def __init__(
        self,
        catalogue: Catalogue,
        rules: list[Rule],
        config: Thresholds,
        new_deadline: Callable[[], Deadline] = Deadline,
    ) -> None:
        """Check the rule set and order it.

        Args:
            catalogue: The rule catalogue.
            rules: The rules to run.
            config: The thresholds.
            new_deadline: Makes the deadline of one file; tests give it
                a clock they control.

        Raises:
            SetupError: A rule has no catalogue entry, or an ID is
                registered twice.
        """
        self.catalogue = catalogue
        self.config = config
        self.new_deadline = (
            new_deadline  # one per file; tests give it a clock they control
        )
        self.rules = sorted(rules, key=lambda rule: rule.rule_id)
        for index, rule in enumerate(self.rules):
            if not catalogue.has(rule.rule_id):
                raise SetupError(f"rule {rule.rule_id} has no catalogue entry")
            if index and self.rules[index - 1].rule_id == rule.rule_id:
                raise SetupError(f"rule {rule.rule_id} is registered twice")

    def check(self, sources: list[SourceFile]) -> Verdict:
        """Check each source file.

        Args:
            sources: The files, sorted by path (sources.load does this).

        Returns:
            The verdict.

        Raises:
            InternalError: A file took too long.
        """
        cat = self.catalogue
        verdict = Verdict(
            identity=Identity(
                checker=version.NAME,
                checker_version=version.VERSION,
                standard_name=cat.standard_name,
                standard_version=cat.standard_version,
                constitution_version=cat.constitution_version,
                parser_name=version.PARSER_NAME,
                parser_version=version.PARSER_VERSION,
            ),
            config=self.config.as_dict(),
            rules_in_standard=len(cat.rules),
            rules_checked=len(self.rules),
            catalogue_sha256=cat.sha256,
        )
        verdict.files = [self._check_file(source) for source in sources]
        verdict.finalise()
        return verdict

    def _check_file(self, source: SourceFile) -> FileVerdict:
        """Check one file within the time limit.

        Args:
            source: The file being judged.

        Returns:
            The verdict on the file.

        Raises:
            InternalError: The file took too long.
        """
        deadline = self.new_deadline()
        source.checkpoint = deadline.check
        try:
            return self._check_rules(source, deadline)
        except TimeLimitError as error:
            raise InternalError(f"{source.path} {error}") from error

    def _check_rules(
        self, source: SourceFile, deadline: Deadline
    ) -> FileVerdict:
        """Run every rule on a file.

        Args:
            source: The file being judged.
            deadline: The time left for the file.

        Returns:
            The verdict on the file.
        """
        tier = tier_of(
            source,
            self.config.tiers.max_small_lines,
            self.config.tiers.max_medium_lines,
        )
        file = FileVerdict(
            path=source.path,
            tier=tier,
            facts=FileFacts(
                sha256=source.sha256,
                size=len(source.raw),
                parsed=source.outline is not None,
            ),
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
        self, rule: Rule, source: SourceFile, tier: str, file: FileVerdict
    ) -> list[tuple[int, Finding]]:
        """Run one rule if it applies, and record what happened.

        Args:
            rule: The rule.
            source: The file being judged.
            tier: The tier of the file, or None.
            file: The verdict on the file, which is added to.

        Returns:
            Its findings, each with its stage.
        """
        info = self.catalogue.rule(rule.rule_id)
        if not _applies_to_tier(info.tiers, tier):
            return _set_aside(file, rule.rule_id, info.stage, OUTSIDE_TIER)
        try:
            outcome = self._run(rule, source)
        except RuleFailedError as failed:
            file.rule_failures.append(failed.failure)
            return []
        if not outcome.applicable:
            reason = NO_TREE if source.outline is None else NOTHING_TO_CHECK
            return _set_aside(file, rule.rule_id, info.stage, reason)
        file.rules_applied.append(rule.rule_id)
        file.rule_records.append(
            RuleRecord(
                rule.rule_id,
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
        """Run the check of one rule.

        A rule that raises an error is recorded as a failure and the
        other rules still run (decision 028); it is never read as a
        pass.

        Args:
            rule: The rule.
            source: The file being judged.

        Returns:
            The outcome.

        Raises:
            RuleFailedError: The rule raised an error.
            TimeLimitError: The file took too long.
        """
        try:
            return rule.check(source, self.config)
        except TimeLimitError:
            # Not a defect in the rule: the file is too big for the time
            # allowed.
            raise
        except Exception as error:
            raise RuleFailedError(
                RuleFailure(
                    rule.rule_id,
                    f"{type(error).__name__}: {error}",
                    _raised_at(error),
                )
            ) from error

    def _finding(self, rule: Rule, found: RuleFinding) -> Finding:
        """Join a finding with what the catalogue says of its rule.

        Args:
            rule: The rule.
            found: What the rule found.

        Returns:
            The finding.
        """
        info = self.catalogue.rule(rule.rule_id)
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
