# python-kind: library
"""What a rule is.

A rule is a small class with an ID and a `check` method. It is given one
script and the thresholds, and says where the script breaks it. It does
not read files, the clock or the environment, and it does not look at
other rules' results (PRD F2, section 10).

The rule's text, reason, fix and principles are not here. They live in
bashcheck/data/rules.json, and the orchestrator joins them to each
finding (PRD F10).
"""
from __future__ import annotations

__all__ = ["CommandRule", "Finding", "Outcome", "Rule", "TreeRule", "plural"]

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Collection, Iterable

from bashcheck.commands import calls, effective_command
from bashcheck.config import Thresholds
from bashcheck.externals import external_commands
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.sources import SourceFile


@dataclass(frozen=True)
class Finding:
    """One place where a script breaks a rule."""

    line: int  # 1-based
    column: int  # 1-based, in bytes
    detail: str  # what is wrong here, in plain words


@dataclass
class Outcome:
    """What a rule found in one script.

    applicable is False when the script has nothing for the rule to
    check (PRD section 11); the rule then produces no finding and cannot
    fail the file.
    """

    applicable: bool = False
    findings: list[Finding] = field(default_factory=list)


class Rule(ABC):
    """The base class of every rule.

    Base class. Set `rule_id` to the rule's full ID and override
    `check`.
    """

    rule_id = ""

    @abstractmethod
    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge one file.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """

    @property
    def short_id(self) -> str:
        """The rule ID without the `BSH-` prefix.

        Returns:
            The short ID.
        """
        return self.rule_id.replace("BSH-", "", 1)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.rule_id}>"


class TreeRule(Rule):
    """A rule that reads the parsed script.

    A rule that reads the parsed script. It is not applicable to a file
    that does not parse.

    Write `check_tree`. The parse guard lives here, so a rule cannot
    forget it (PRD section 11: a file that cannot be parsed fails
    PRS-001, and the rules that need a tree have nothing to apply to).
    """

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge one file, if it parses.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found, or not applicable.
        """
        tree = source.outline
        if tree is None:
            return Outcome()
        return self.check_tree(tree, source, config)

    @abstractmethod
    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the parsed script of one file.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """


class CommandRule(TreeRule):
    """A rule about how particular commands are used.

    A rule about how particular commands are used. Write
    `check_command`.

    `commands` names the commands the rule is about; empty means every
    command. The rule is applicable when the file uses at least one of
    them. `external` chooses between commands that are not part of Bash
    (the default) and every simple command, builtins included. Wrappers
    such as `sudo` and `env` are looked through.
    """

    commands: Collection[str] = ()
    external = True

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Pass each command the rule is about to `check_command`.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        if self.external:
            uses = external_commands(tree)
        else:
            uses = [(node, *effective_command(node)) for node in calls(tree)]
        for node, name, args in uses:
            if self.commands and name not in self.commands:
                continue
            outcome.applicable = True
            outcome.findings.extend(self.check_command(node, name, args))
        return outcome

    @abstractmethod
    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge one use of a command.

        Args:
            node: The command statement.
            name: The name of the command.
            args: Its arguments.

        Returns:
            The findings for this use.
        """


def plural(count: int, noun: str) -> str:
    """A count and its noun, for finding details.

    `1 blank line`, `2 blank lines`: a count and its noun, for finding
    details.

    Args:
        count: The number of things.
        noun: The noun in the singular.

    Returns:
        The text, such as `2 blank lines`.
    """
    return f"{count} {noun}" + ("" if count == 1 else "s")
