# python-kind: library
"""BAN: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = ["_SIMPLE", "_CommandBan", "_TreeBan", "_runs"]

from abc import abstractmethod
from typing import Callable

from bashcheck.commands import calls, effective_command
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile


_SIMPLE = "simple"


class _CommandBan(TreeRule):
    """A rule about certain simple commands.

    `subject` picks the commands the rule is about; a file with none has
    nothing to check, so the rule is not applicable. With no subject,
    every simple command is a subject, and the rule applies to any file
    that has a statement. `problem` returns what is wrong with a
    subject, or nothing.
    """

    def subject(self, node: Node) -> bool:
        """Say whether the rule judges a command.

        Args:
            node: The command.

        Returns:
            True unless a rule narrows it.
        """
        return True

    @abstractmethod
    def problem(self, node: Node) -> str:
        """Say what is wrong with a command the rule judges.

        Args:
            node: The command.

        Returns:
            What is wrong, or empty when the command is allowed.
        """

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Report each command the rule judges and finds wrong.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        if type(self).subject is _CommandBan.subject:
            outcome.applicable = bool(tree.script.body)
        for node in calls(tree):
            if not self.subject(node):
                continue
            outcome.applicable = True
            detail = self.problem(node)
            if detail:
                outcome.findings.append(Finding(node.line, node.col, detail))
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


class _TreeBan(Rule):
    """A rule found by looking through the whole file.

    A rule found by looking through the whole file. Applicable to any
    file that has a statement.
    """

    @abstractmethod
    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks the rule in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge a file that has at least one statement.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        return Outcome(
            True,
            sorted(
                self.find(tree),
                key=lambda finding: (finding.line, finding.column),
            ),
        )


def _runs(names) -> Callable[[Node], bool]:
    """A subject: commands whose effective command is one of the names.

    A subject: the commands whose effective command is one of the names.

    Args:
        names: The command names.

    Returns:
        A test of one command.
    """
    return lambda node: effective_command(node)[0] in names
