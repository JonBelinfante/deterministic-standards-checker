"""The orchestrator: runs every rule on every file, joins each finding to the catalogue, and orders the results
(design sections 4.6 and 4.7). It holds no rule logic and does no input or output.

The catalogue, the rules and the deadline are given to it, not built here (dependency inversion, design 4.3). A rule that
raises, returns something other than an Outcome, or reaches the time limit stops the run with DidNotRunError (exit 3): an
internal fault is never a pass. A rule whose catalogue target is not the file's target is not applicable (decision 006).
"""
from dataclasses import dataclass, field
from typing import Callable, List, Sequence

from .catalogue import Catalogue
from .deadline import Deadline
from .exits import DidNotRunError
from .rules.base import Outcome, Rule
from .sources import SourceFile
from .target import target_of


@dataclass(frozen=True)
class Report:
    """One place where one file breaks one rule, with the catalogue's text joined to it."""

    rule: str  # full ID, for example DKF-STRUCT-005
    stage: int
    principles: tuple
    line: int
    column: int
    detail: str  # what is wrong here, from the rule
    reason: str  # why the rule exists, from the catalogue
    fix: str  # how to fix it, from the catalogue


@dataclass
class FileResult:
    path: str
    target: str
    applied: List[str] = field(default_factory=list)  # rules that applied, whether they passed or failed
    not_applicable: List[str] = field(default_factory=list)
    reports: List[Report] = field(default_factory=list)

    @property
    def conforms(self) -> bool:
        return not self.reports


class Orchestrator:
    def __init__(self, catalogue: Catalogue, rules: Sequence[Rule], deadline_factory: Callable[[], Deadline]) -> None:
        ids = [rule.id for rule in rules]
        if len(set(ids)) != len(ids):
            raise DidNotRunError("a rule is registered twice")
        for rule_id in ids:
            if not catalogue.has(rule_id):
                raise DidNotRunError(f"rule {rule_id} is not in the catalogue")
        self.catalogue = catalogue
        self.rules = sorted(rules, key=lambda rule: rule.id)
        self.deadline_factory = deadline_factory

    def check(self, sources: Sequence[SourceFile]) -> List[FileResult]:
        """Check each file, in byte order of its path."""
        ordered = sorted(sources, key=lambda source: source.path.encode("utf-8"))
        return [self._check_file(source) for source in ordered]

    def _check_file(self, source: SourceFile) -> FileResult:
        deadline = self.deadline_factory()
        target = target_of(source.tree) if source.tree is not None else "linux"
        result = FileResult(source.path, target)
        for rule in self.rules:
            deadline.check(source.path)
            info = self.catalogue.rule(rule.id)
            if info.targets != "any" and info.targets != target:
                result.not_applicable.append(rule.id)
                continue
            outcome = self._run(rule, source)
            deadline.check(source.path)
            if not outcome.applicable:
                if outcome.findings:
                    raise DidNotRunError(f"rule {rule.id} reported findings on {source.path} but is not applicable")
                result.not_applicable.append(rule.id)
                continue
            result.applied.append(rule.id)
            for finding in outcome.findings:
                result.reports.append(Report(
                    rule=rule.id,
                    stage=info.stage,
                    principles=tuple(info.principles),
                    line=finding.line,
                    column=finding.column,
                    detail=finding.detail,
                    reason=info.why,
                    fix=info.fix,
                ))
        result.reports.sort(key=lambda report: (report.stage, report.line, report.column, report.rule))
        return result

    @staticmethod
    def _run(rule: Rule, source: SourceFile) -> Outcome:
        try:
            outcome = rule.check(source)
        except DidNotRunError:
            raise
        except Exception as error:
            raise DidNotRunError(f"rule {rule.id} failed on {source.path} ({type(error).__name__})") from error
        if not isinstance(outcome, Outcome):
            raise DidNotRunError(f"rule {rule.id} did not return an outcome for {source.path}")
        return outcome
