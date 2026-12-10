# python-kind: library
"""INT: scripts that talk to a person (INT-001 to INT-005)."""
from __future__ import annotations

__all__ = ["Int001", "Int002", "Int003", "Int004", "Int005"]

from bashcheck.commands import effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import imports_interactive, interactive_imports
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.int_shared import (
    colour_findings,
    declared,
    interactive_calls,
    prompt_constructs,
)
from bashcheck.sources import SourceFile


class Int001(Rule):
    """`# Interactive: yes` is well formed and the library is used."""

    rule_id = "BSH-INT-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-INT-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        field = declared(source)
        tree = source.outline
        if field is None or tree is None:
            return Outcome()
        if header_of(source).kind == "library":
            return Outcome(
                True,
                [Finding(field.line, 1, "only an executable is interactive")],
            )
        if field.value != "yes":
            return Outcome(
                True,
                [
                    Finding(
                        field.line,
                        1,
                        "`# Interactive:` has the value `yes` and no other",
                    )
                ],
            )
        return Outcome(True, _library_findings(tree, field.line))


def _library_findings(tree: Outline, line: int) -> list[Finding]:
    """An interactive script imports the library and uses it.

    Args:
        tree: The parsed script.
        line: The line of the header field.

    Returns:
        The findings.
    """
    if not imports_interactive(tree):
        return [
            Finding(
                line,
                1,
                "an interactive script imports `interactive.sh`",
            )
        ]
    if not interactive_calls(tree):
        return [
            Finding(
                line,
                1,
                "an interactive script calls `ask`, `confirm` or `paint`",
            )
        ]
    return []


class Int002(Rule):
    """An interactive script asks only through `ask` and `confirm`."""

    rule_id = "BSH-INT-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-INT-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None or declared(source) is None:
            return Outcome()
        return Outcome(
            True,
            [
                Finding(line, column, f"{what} is not used; ask with "
                        "`ask` or `confirm`")
                for line, column, what in prompt_constructs(tree)
            ],
        )


def _has_yes_option(tree: Outline) -> bool:
    """Say whether a `case` has a branch for `--yes`.

    Args:
        tree: The parsed script.

    Returns:
        True if it has.
    """
    for node in tree.walk():
        if node.kind != "case":
            continue
        for branch in node.branches:
            if any(literal(word) == "--yes" for word in branch.patterns):
                return True
    return False


def _assume_is_a_variable(word) -> bool:
    """Say whether the first argument of `confirm` is a variable.

    It is `"${name}"`, so the answer can follow `--yes`.

    Args:
        word: The argument.

    Returns:
        True if it is.
    """
    return literal(word) is None and not any(
        part.kind == "lit" and part.text.strip("\"'")
        for part in word.parts
    )


class Int003(Rule):
    """`confirm` is given the value of `--yes`."""

    rule_id = "BSH-INT-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-INT-003.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None or declared(source) is None:
            return Outcome()
        confirms = [
            node
            for node in interactive_calls(tree)
            if effective_command(node)[0] == "confirm"
        ]
        if not confirms:
            return Outcome()
        findings = _confirm_findings(tree, confirms)
        return Outcome(True, findings)


def _confirm_findings(tree: Outline, confirms: list[Node]) -> list[Finding]:
    """Judge the calls of `confirm` and the `--yes` option.

    Args:
        tree: The parsed script.
        confirms: The calls of `confirm`, at least one.

    Returns:
        The findings.
    """
    findings = [
        Finding(
            node.line,
            node.col,
            "`confirm` takes the answer-yes value from a variable "
            "as its first argument, then the question",
        )
        for node in confirms
        if not _well_formed(effective_command(node)[1])
    ]
    if not _has_yes_option(tree):
        findings.append(
            Finding(
                confirms[0].line,
                confirms[0].col,
                "a script that calls `confirm` has a `--yes` option",
            )
        )
    return findings


def _well_formed(args) -> bool:
    """Say whether a call of `confirm` has its two arguments.

    Args:
        args: The words after `confirm`.

    Returns:
        True if the first is a variable and there are two.
    """
    return len(args) == 2 and _assume_is_a_variable(args[0])


class Int004(Rule):
    """Colour is written only through `paint`."""

    rule_id = "BSH-INT-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-INT-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        return Outcome(True, colour_findings(tree))


class Int005(Rule):
    """A script that is not declared interactive does not prompt."""

    rule_id = "BSH-INT-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-INT-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None or declared(source) is not None:
            return Outcome()
        findings = [
            Finding(
                node.line,
                node.col,
                "`interactive.sh` is imported, so the header says "
                "`# Interactive: yes`",
            )
            for node in interactive_imports(tree)
        ]
        findings += [
            Finding(
                line,
                column,
                f"{what} makes this script interactive, so the header "
                "says `# Interactive: yes`",
            )
            for line, column, what in prompt_constructs(tree)
        ]
        return Outcome(True, findings)
