# python-kind: library
"""The orchestrator: run every rule on every file and order the results.

It joins each finding to the catalogue (design sections 4.6 and 4.7). It
holds no rule logic and does no input or output.

The catalogue, the rules and the deadline are given to it, not built
here (dependency inversion, design 4.3). A rule that raises, returns
something other than an Outcome, or reaches the time limit stops the run
with `DidNotRunError` (exit 3): an internal fault is never a pass. A
rule whose catalogue target is not the file's target is not applicable
(decision 006).
"""

from __future__ import annotations

__all__ = ["FileResult", "Orchestrator", "Report"]

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import NamedTuple

from dockerfilecheck.catalogue import Catalogue, RuleInfo
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.exits import DidNotRunError
from dockerfilecheck.rules.base import Outcome, Rule
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.target import LINUX, target_of

ANY_TARGET = "any"
ENCODING = "utf-8"


@dataclass(frozen=True)
class Report:
    """One place where one file breaks one rule.

    The text of the catalogue is joined to it.

    Attributes:
        rule: The full ID, for example DKF-STRUCT-005.
        stage: The reporting stage of the rule.
        principles: The principles the rule serves.
        line: The line of the finding.
        column: The column of the finding.
        detail: What is wrong here, from the rule.
        reason: Why the rule exists, from the catalogue.
        fix: How to fix it, from the catalogue.
    """

    rule: str
    stage: int
    principles: tuple[str, ...]
    line: int
    column: int
    detail: str
    reason: str
    fix: str


@dataclass
class FileResult:
    """What the rules found in one file.

    Attributes:
        path: The path of the file.
        target: The target of the file, `linux` or `windows`.
        applied: The rules that applied, whether they passed or failed.
        not_applicable: The rules that did not apply.
        reports: The findings.
    """

    path: str
    target: str
    applied: list[str] = field(default_factory=list)
    not_applicable: list[str] = field(default_factory=list)
    reports: list[Report] = field(default_factory=list)

    @property
    def conforms(self) -> bool:
        """Say whether the file has no finding.

        Returns:
            Whether the file conforms.
        """
        return not self.reports


class ReportOrder(NamedTuple):
    """The key that orders findings.

    Attributes:
        stage: The stage of the rule.
        line: The line of the finding.
        column: The column of the finding.
        rule: The ID of the rule.
    """

    stage: int
    line: int
    column: int
    rule: str


def report_order(report: Report) -> ReportOrder:
    """Give the key that orders findings.

    Args:
        report: The finding.

    Returns:
        The stage, line, column and rule.
    """
    return ReportOrder(report.stage, report.line, report.column, report.rule)


def run_rule(rule: Rule, source: SourceFile) -> Outcome:
    """Run one rule, and refuse a fault of any kind.

    Args:
        rule: The rule.
        source: The file.

    Returns:
        The outcome.

    Raises:
        DidNotRunError: The rule failed or gave no outcome.
    """
    try:
        outcome = rule.check(source)
    except DidNotRunError:
        raise
    except Exception as error:
        name = type(error).__name__
        raise DidNotRunError(
            f"rule {rule.rule_id} failed on {source.path} ({name})"
        ) from error
    if not isinstance(outcome, Outcome):
        raise DidNotRunError(
            f"rule {rule.rule_id} did not return an outcome for {source.path}"
        )
    return outcome


def join(rule: Rule, info: RuleInfo, outcome: Outcome) -> list[Report]:
    """Join the text of the catalogue to each finding of a rule.

    Args:
        rule: The rule.
        info: The catalogue entry of the rule.
        outcome: What the rule found.

    Returns:
        A report for each finding.
    """
    return [
        Report(
            rule=rule.rule_id,
            stage=info.stage,
            principles=tuple(info.principles),
            line=finding.line,
            column=finding.column,
            detail=finding.detail,
            reason=info.why,
            fix=info.fix,
        )
        for finding in outcome.findings
    ]


class Orchestrator:
    """Run a list of rules on a list of files.

    Attributes:
        catalogue: The catalogue that the rules belong to.
        rules: The rules, in order of their IDs.
        deadline_factory: Starts a deadline for each file.
    """

    def __init__(
        self,
        catalogue: Catalogue,
        rules: Sequence[Rule],
        deadline_factory: Callable[[], Deadline],
    ) -> None:
        """Check the rules against the catalogue.

        Args:
            catalogue: The catalogue.
            rules: The rules to run, in any order.
            deadline_factory: Starts a deadline for each file.

        Raises:
            DidNotRunError: A rule is listed twice, or is not in the
                catalogue.
        """
        ids = [rule.rule_id for rule in rules]
        if len(set(ids)) != len(ids):
            raise DidNotRunError("a rule is registered twice")
        for rule_id in ids:
            if not catalogue.has(rule_id):
                raise DidNotRunError(
                    f"rule {rule_id} is not in the catalogue"
                )
        self.catalogue = catalogue
        self.rules = sorted(rules, key=lambda rule: rule.rule_id)
        self.deadline_factory = deadline_factory

    def check(self, sources: Sequence[SourceFile]) -> list[FileResult]:
        """Check each file, in byte order of its path.

        Args:
            sources: The files.

        Returns:
            The result for each file.
        """
        ordered = sorted(
            sources, key=lambda source: source.path.encode(ENCODING)
        )
        return [self.check_file(source) for source in ordered]

    def check_file(self, source: SourceFile) -> FileResult:
        """Run every rule on one file, under one deadline.

        Args:
            source: The file.

        Returns:
            The result for the file.

        Raises:
            DidNotRunError: A rule failed, or the time limit was
                reached.
        """
        deadline = self.deadline_factory()
        target = LINUX
        if source.tree is not None:
            target = target_of(source.tree)
        result = FileResult(source.path, target)
        for rule in self.rules:
            deadline.check(source.path)
            self.apply(rule, source, result, deadline)
        result.reports.sort(key=report_order)
        return result

    def apply(
        self,
        rule: Rule,
        source: SourceFile,
        result: FileResult,
        deadline: Deadline,
    ) -> None:
        """Run one rule on one file and add what it found.

        Args:
            rule: The rule.
            source: The file.
            result: The result for the file, which is added to.
            deadline: The time limit of the file.

        Raises:
            DidNotRunError: The rule reported findings but is not
                applicable.
        """
        info = self.catalogue.rule(rule.rule_id)
        if info.targets not in (ANY_TARGET, result.target):
            result.not_applicable.append(rule.rule_id)
            return
        outcome = run_rule(rule, source)
        deadline.check(source.path)
        if outcome.applicable:
            result.applied.append(rule.rule_id)
            result.reports.extend(join(rule, info, outcome))
            return
        if outcome.findings:
            raise DidNotRunError(
                f"rule {rule.rule_id} reported findings on {source.path} "
                "but is not applicable"
            )
        result.not_applicable.append(rule.rule_id)
