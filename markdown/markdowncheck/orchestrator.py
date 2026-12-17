# python-kind: library
"""The orchestrator: run every rule on every file and order the results.

It joins each finding to the catalogue and holds no rule logic. It does
no input or output (design 4.7). The catalogue, the rules and the
deadline are given to it, not built here (dependency inversion, design
4.4).

A rule that raises, returns something other than an `Outcome`, or
reaches the time limit stops the run with `DidNotRunError` (exit 3). An
internal fault is never a pass. The message names the rule, the file and
the kind of fault, and never a value from the file.
"""

__all__ = ["Orchestrator"]

from collections.abc import Callable, Sequence
from typing import NamedTuple

from markdowncheck import catalogue, deadline, verdict
from markdowncheck.exits import DidNotRunError
from markdowncheck.rules import base
from markdowncheck.sources import Source


class Orchestrator:
    """Run a list of rules on a list of files.

    Attributes:
        catalogue: The catalogue that the rules belong to.
        rules: The rules, in order of their identifiers.
        deadline_factory: Starts a deadline for each file.
    """

    def __init__(
        self,
        data: catalogue.Catalogue,
        rules: Sequence[base.Rule],
        deadline_factory: Callable[[], deadline.Deadline],
    ) -> None:
        """Check the rules against the catalogue.

        Args:
            data: The catalogue.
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
            if not data.has(rule_id):
                raise DidNotRunError(f"rule {rule_id} is not in the catalogue")
        self.catalogue = data
        self.rules = sorted(rules, key=lambda rule: rule.rule_id)
        self.deadline_factory = deadline_factory

    def check(
        self, sources: Sequence[Source]
    ) -> tuple[verdict.FileResult, ...]:
        """Check each file, in byte order of its path.

        Args:
            sources: The files.

        Returns:
            The result for each file.

        Raises:
            DidNotRunError: A rule failed, or a file took too long.
        """
        ordered = sorted(sources, key=lambda item: item.path.encode("utf-8"))
        return tuple(self.check_file(source) for source in ordered)

    def check_file(self, source: Source) -> verdict.FileResult:
        """Run every rule on one file, under one deadline.

        Args:
            source: The file being judged.

        Returns:
            The reports of the file, and the rules that applied.
        """
        limit = self.deadline_factory()
        applied: list[str] = []
        skipped: list[str] = []
        staged: list[tuple[int, verdict.Report]] = []
        for rule in self.rules:
            outcome = self.run(rule, source, limit)
            if outcome.applicable:
                applied.append(rule.rule_id)
                staged += self.join(rule, outcome)
            else:
                skipped.append(rule.rule_id)
        staged.sort(key=report_order)
        reports = tuple(report for _, report in staged)
        return verdict.FileResult(
            source.path, reports, tuple(applied), tuple(skipped)
        )

    def run(
        self, rule: base.Rule, source: Source, limit: deadline.Deadline
    ) -> base.Outcome:
        """Run one rule.

        A fault of any kind stops the run.

        Args:
            rule: The rule.
            source: The file being judged.
            limit: The limit.

        Returns:
            What the rule found in the file.
        """
        try:
            limit.check(source.path)
            outcome = self.answer(rule, source)
            limit.check(source.path)
        except deadline.TimeLimitError as error:
            raise DidNotRunError(str(error)) from error
        return self.checked(rule, source, outcome)

    def answer(self, rule: base.Rule, source: Source) -> object:
        """Ask one rule about one file.

        Whatever the rule raises is replaced, its own `DidNotRunError`
        or a request to exit included, because its message could quote
        the file and an exit could look like a pass.

        Args:
            rule: The rule.
            source: The file being judged.

        Returns:
            What the rule answered, not yet checked.

        Raises:
            DidNotRunError: The rule raised. The message names the rule,
                the file and the kind of fault only.
        """
        try:
            return rule.check(source)
        except (Exception, SystemExit) as error:
            name = type(error).__name__
            raise DidNotRunError(
                f"rule {rule.rule_id} failed on {source.path} ({name})"
            ) from error

    def checked(
        self, rule: base.Rule, source: Source, outcome: object
    ) -> base.Outcome:
        """Refuse an answer that is not an outcome.

        It also refuses an outcome that contradicts itself.

        Args:
            rule: The rule.
            source: The file being judged.
            outcome: The outcome.

        Returns:
            The outcome, unchanged, when it is a valid one.
        """
        if not is_outcome(outcome):
            raise DidNotRunError(
                f"rule {rule.rule_id} did not return an outcome "
                f"for {source.path}"
            )
        if outcome.findings and not outcome.applicable:
            raise DidNotRunError(
                f"rule {rule.rule_id} reported findings on {source.path} "
                "but is not applicable"
            )
        return outcome

    def join(
        self, rule: base.Rule, outcome: base.Outcome
    ) -> list[tuple[int, verdict.Report]]:
        """Add the principles.

        Reason and fix of the catalogue to each finding, with the stage
        of the rule.

        Args:
            rule: The rule.
            outcome: The outcome.

        Returns:
            A pair of the stage and the report, for each finding.
        """
        info = self.catalogue.rule(rule.rule_id)
        return [
            (
                info.stage,
                verdict.Report(
                    rule.rule_id, info.principles, found.line, found.column,
                    found.detail, info.why, info.fix,
                ),
            )
            for found in outcome.findings
        ]


def is_outcome(answer: object) -> bool:
    """Say whether an answer is an outcome that holds only findings.

    Args:
        answer: What a rule answered.

    Returns:
        True for an `Outcome` whose findings are a tuple of `Finding`.
    """
    if not isinstance(answer, base.Outcome):
        return False
    if not isinstance(answer.findings, tuple):
        return False
    return all(isinstance(found, base.Finding) for found in answer.findings)


class ReportOrder(NamedTuple):
    """The key that orders findings.

    The detail is last, so two findings at one place have a fixed order.

    Attributes:
        stage: The stage of the rule.
        line: The line of the finding.
        column: The column of the finding.
        rule: The identifier of the rule.
        detail: What was found.
    """

    stage: int
    line: int
    column: int
    rule: str
    detail: str


def report_order(staged: tuple[int, verdict.Report]) -> ReportOrder:
    """Give the key that orders a finding.

    Args:
        staged: The stage of the rule, and the report.

    Returns:
        The stage, line, column, rule and detail of the report.
    """
    stage, report = staged
    return ReportOrder(
        stage, report.line, report.column, report.rule, report.detail
    )
