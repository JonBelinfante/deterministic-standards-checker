# python-kind: library
"""The orchestrator: run every rule on every file and order the results.

It joins each finding to the catalogue and holds no rule logic. It does no
input or output (design 4.7). The catalogue, the rules and the deadline are
given to it, not built here (dependency inversion, design 4.4).

A rule that raises, returns something other than an `Outcome`, or reaches
the time limit stops the run with `DidNotRun` (exit 3). An internal fault is
never a pass. The message names the rule, the file and the kind of fault,
and never a value from the file.
"""

from collections.abc import Callable, Sequence

from pythoncheck import catalogue, deadline, verdict
from pythoncheck.exits import DidNotRun
from pythoncheck.rules import base
from pythoncheck.sources import Source

__all__ = ["Orchestrator"]


class Orchestrator:
    """Runs a list of rules on a list of files."""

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
            DidNotRun: A rule is listed twice, or is not in the catalogue.
        """
        ids = [rule.id for rule in rules]
        if len(set(ids)) != len(ids):
            raise DidNotRun("a rule is registered twice")
        for rule_id in ids:
            if not data.has(rule_id):
                raise DidNotRun(f"rule {rule_id} is not in the catalogue")
        self.catalogue = data
        self.rules = sorted(rules, key=lambda rule: rule.id)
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
            DidNotRun: A rule failed, or a file took too long.
        """
        ordered = sorted(sources, key=lambda s: s.path.encode("utf-8"))
        return tuple(self.check_file(source) for source in ordered)

    def check_file(self, source: Source) -> verdict.FileResult:
        """Run every rule on one file, under one deadline."""
        limit = self.deadline_factory()
        applied: list[str] = []
        skipped: list[str] = []
        staged: list[tuple[int, verdict.Report]] = []
        for rule in self.rules:
            outcome = self.run(rule, source, limit)
            if outcome.applicable:
                applied.append(rule.id)
                staged += self.join(rule, outcome)
            else:
                skipped.append(rule.id)
        staged.sort(key=report_order)
        reports = tuple(report for _, report in staged)
        return verdict.FileResult(
            source.path, source.profile, reports, tuple(applied),
            tuple(skipped),
        )

    def run(
        self, rule: base.Rule, source: Source, limit: deadline.Deadline
    ) -> base.Outcome:
        """Run one rule. A fault of any kind stops the run."""
        try:
            limit.check(source.path)
            outcome = rule.check(source)
            limit.check(source.path)
        except deadline.TimeLimit as error:
            raise DidNotRun(str(error)) from error
        except DidNotRun:
            raise
        except Exception as error:
            name = type(error).__name__
            raise DidNotRun(
                f"rule {rule.id} failed on {source.path} ({name})"
            ) from error
        return self.checked(rule, source, outcome)

    def checked(
        self, rule: base.Rule, source: Source, outcome: object
    ) -> base.Outcome:
        """Refuse an answer that is not an outcome, or that contradicts
        itself."""
        if not isinstance(outcome, base.Outcome):
            raise DidNotRun(
                f"rule {rule.id} did not return an outcome for {source.path}"
            )
        if outcome.findings and not outcome.applicable:
            raise DidNotRun(
                f"rule {rule.id} reported findings on {source.path} "
                "but is not applicable"
            )
        return outcome

    def join(
        self, rule: base.Rule, outcome: base.Outcome
    ) -> list[tuple[int, verdict.Report]]:
        """Add the principles, reason and fix of the catalogue to each
        finding, with the stage of the rule."""
        info = self.catalogue.rule(rule.id)
        return [
            (
                info.stage,
                verdict.Report(
                    rule.id, info.principles, found.line, found.column,
                    found.detail, info.why, info.fix,
                ),
            )
            for found in outcome.findings
        ]


def report_order(staged: tuple[int, verdict.Report]) -> tuple:
    """Give the key that orders findings: stage, line, column, rule, detail.

    The detail is last, so two findings at one place have a fixed order.
    """
    stage, report = staged
    return (stage, report.line, report.column, report.rule, report.detail)
