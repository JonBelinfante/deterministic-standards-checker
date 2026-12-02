# python-kind: library
"""The orchestrator: it runs every rule on every file.

It joins each finding to the catalogue and orders the results (design
sections 4.6 and 4.7). It holds no rule logic and does no input or
output. The catalogue, the rules and the deadline are given to it, not
built here (dependency inversion, design 4.3). A rule that raises,
returns something other than an Outcome, or reaches the time limit stops
the run with DidNotRunError (exit 3): an internal fault is never a pass.
"""

from __future__ import annotations

__all__ = ["FileResult", "Orchestrator", "Report"]

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from composecheck.catalogue import Catalogue
from composecheck.deadline import Deadline
from composecheck.exits import DidNotRunError
from composecheck.rules.base import Outcome, Rule
from composecheck.sources import SourceFile


@dataclass(frozen=True)
class Report:
    """One place where one file breaks one rule, with its text.

    Attributes:
        rule: The full ID, for example CMP-STRUCT-005.
        stage: The reporting stage.
        principles: The identifiers of the principles.
        line: The line, counted from 1.
        column: The column, counted from 1.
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
    """What the checker found in one file.

    Attributes:
        path: The path relative to the root.
        kind: The declared kind, or None.
        applied: The rules that applied, whether they passed or failed.
        not_applicable: The rules that had nothing to check.
        reports: The places where the file breaks rules.
    """

    path: str
    kind: str | None
    applied: list[str] = field(default_factory=list)
    not_applicable: list[str] = field(default_factory=list)
    reports: list[Report] = field(default_factory=list)

    @property
    def conforms(self) -> bool:
        """Say whether the file conforms.

        Returns:
            True when nothing was reported.
        """
        return not self.reports


class Orchestrator:
    """Runs the rules on the files.

    Attributes:
        catalogue: The catalogue.
        rules: The rules, in order of their IDs.
        deadline_factory: Starts the time limit of one file.
    """

    def __init__(
        self,
        catalogue: Catalogue,
        rules: Sequence[Rule],
        deadline_factory: Callable[[], Deadline],
    ) -> None:
        """Check that the rules are known and each is registered once.

        Args:
            catalogue: The catalogue.
            rules: The rules.
            deadline_factory: Starts the time limit of one file.

        Raises:
            DidNotRunError: A rule is registered twice or is not in the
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
            The result of each file.
        """
        ordered = sorted(
            sources, key=lambda source: source.path.encode("utf-8")
        )
        return [self._check_file(source) for source in ordered]

    def _check_file(self, source: SourceFile) -> FileResult:
        # The result of one file, within its time limit.
        deadline = self.deadline_factory()
        result = FileResult(source.path, source.kind)
        for rule in self.rules:
            deadline.check(source.path)
            outcome = _run(rule, source)
            deadline.check(source.path)
            self._record(result, rule.rule_id, outcome)
        result.reports.sort(
            key=lambda report: (
                report.stage, report.line, report.column, report.rule
            )
        )
        return result

    def _record(
        self, result: FileResult, rule_id: str, outcome: Outcome
    ) -> None:
        # Add what one rule found to the result of a file.
        if not outcome.applicable:
            if outcome.findings:
                raise DidNotRunError(
                    f"rule {rule_id} reported findings on {result.path} "
                    "but is not applicable"
                )
            result.not_applicable.append(rule_id)
            return
        result.applied.append(rule_id)
        info = self.catalogue.rule(rule_id)
        result.reports.extend(
            Report(
                rule=rule_id,
                stage=info.stage,
                principles=tuple(info.principles),
                line=finding.line,
                column=finding.column,
                detail=finding.detail,
                reason=info.why,
                fix=info.fix,
            )
            for finding in outcome.findings
        )


def _run(rule: Rule, source: SourceFile) -> Outcome:
    # The outcome of one rule; any fault stops the run.
    try:
        outcome = rule.check(source)
    except DidNotRunError:
        raise
    except Exception as error:
        raise DidNotRunError(
            f"rule {rule.rule_id} failed on {source.path} "
            f"({type(error).__name__})"
        ) from error
    if not isinstance(outcome, Outcome):
        raise DidNotRunError(
            f"rule {rule.rule_id} did not return an outcome for {source.path}"
        )
    return outcome
