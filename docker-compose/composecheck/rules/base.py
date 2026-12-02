# python-kind: library
"""What a rule is (design section 4.2).

A rule is a class with an ID and one hook. The base class owns `check`, so a rule cannot override it, and the guards
live in the base, so a rule author cannot forget them. A rule says where one file breaks it. It never reads files,
sees other rules, or knows the reason or fix: those come from composecheck/data/rules.json (PRD F10).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from composecheck.services import service_entries
from composecheck.sources import SourceFile


@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule."""

    line: int  # 1-based
    column: int  # 1-based, in bytes
    detail: str  # what is wrong here, in plain words


@dataclass
class Outcome:
    """What a rule found in one file. applicable is False when the file has nothing for the rule to check; the
    rule then gives no finding and cannot fail the file (design 4.2)."""

    applicable: bool = False
    findings: list = field(default_factory=list)


class Rule:
    """Base class for rules that read the bytes. Set `id` to the full ID and write `check_source`."""

    id = ""

    def check(self, source: SourceFile) -> Outcome:
        return self.check_source(source)

    def check_source(self, source: SourceFile) -> Outcome:
        raise NotImplementedError

    @property
    def short_id(self) -> str:
        return self.id.replace("CMP-", "", 1)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.id}>"


class TreeRule(Rule):
    """A rule that reads the parsed file. Write `check_tree`.

    Not applicable to a file that does not parse (the tree is None). With `complete_only`, not applicable to a
    component.
    """

    complete_only = False

    def check(self, source: SourceFile) -> Outcome:
        if source.tree is None:
            return Outcome()
        if self.complete_only and source.kind != "complete":
            return Outcome()
        return self.check_tree(source.tree, source)

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        raise NotImplementedError


class ServiceRule(TreeRule):
    """A rule that judges each service on its own. Write `check_service`.

    Applicable when the file has at least one service (F-7). The walk over `services:` lives here.
    """

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        entries = service_entries(tree)
        if not entries:
            return Outcome()
        findings = []
        for key, service in entries:
            findings += self.check_service(key.value, service, source).findings
        return Outcome(True, findings)

    def check_service(self, name: str, service, source: SourceFile) -> Outcome:
        raise NotImplementedError
