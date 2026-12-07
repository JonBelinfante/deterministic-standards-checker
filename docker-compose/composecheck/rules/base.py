# python-kind: library
"""What a rule is (design section 4.2).

A rule is a class with an ID and one hook. The base class owns `check`,
so a rule cannot override it, and the guards live in the base, so a rule
author cannot forget them. A rule says where one file breaks it. It
never reads files, sees other rules, or knows the reason or fix: those
come from composecheck/data/rules.json (PRD F10).
"""

from __future__ import annotations

__all__ = ["Finding", "Outcome", "Rule", "ServiceRule", "TreeRule"]

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import final

from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.yaml.tree import Mapping, Node

ID_PREFIX = "CMP-"
COMPLETE = "complete"


@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule.

    Attributes:
        line: The line, counted from 1.
        column: The column, counted from 1, in bytes.
        detail: What is wrong here, in plain words.
    """

    line: int
    column: int
    detail: str


@dataclass
class Outcome:
    """What a rule found in one file.

    When the file has nothing for the rule to check, `applicable` is
    False, and the rule gives no finding and cannot fail the file
    (design 4.2).

    Attributes:
        applicable: Whether the file has something for the rule.
        findings: The places where the file breaks the rule.
    """

    applicable: bool = False
    findings: list[Finding] = field(default_factory=list)


class Rule(ABC):
    """Base class for rules that read the bytes.

    Set `rule_id` to the full ID and write `check_source`.
    """

    rule_id = ""

    @final
    def check(self, source: SourceFile) -> Outcome:
        """Judge a file.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return self.check_source(source)

    @abstractmethod
    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the bytes of a file.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """

    @property
    def short_id(self) -> str:
        """Give the ID without its prefix.

        Returns:
            The ID without `CMP-`.
        """
        return self.rule_id.replace(ID_PREFIX, "", 1)

    def __repr__(self) -> str:
        """Name the rule.

        Returns:
            The class and the ID.
        """
        return f"<{type(self).__name__} {self.rule_id}>"


class TreeRule(Rule):
    """A rule that reads the parsed file.

    Write `check_tree`. The rule is not applicable to a file that does
    not parse (the tree is None). With `complete_only`, it is not
    applicable to a component either.
    """

    complete_only = False

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the tree of a file, where the rule applies.

        Args:
            source: The file.

        Returns:
            What the rule found, or an outcome that is not applicable.
        """
        if source.tree is None:
            return Outcome()
        if self.complete_only and source.kind != COMPLETE:
            return Outcome()
        return self.check_tree(source.tree, source)

    @abstractmethod
    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the tree.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """


class ServiceRule(TreeRule):
    """A rule that judges each service on its own.

    Write `check_service`. The rule is applicable when the file has at
    least one service (F-7). The walk over `services:` lives here.
    """

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge each service.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found in the services.
        """
        entries = service_entries(tree)
        if not entries:
            return Outcome()
        findings = []
        for key, service in entries:
            findings += self.check_service(key.value, service, source).findings
        return Outcome(True, findings)

    @abstractmethod
    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge one service.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found in the service.
        """
