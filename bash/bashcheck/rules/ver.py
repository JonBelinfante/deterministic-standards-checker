# python-kind: library
"""VER: the Bash version baseline (VER-001, VER-002)."""
from __future__ import annotations

__all__ = ["STRICT_MODE", "TRANSFORM", "Ver001", "Ver002"]

import re

from bashcheck.blocks import matches
from bashcheck.commands import effective_command, has_short_option, literal
from bashcheck.config import Thresholds
from bashcheck.header import header_of
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words, param_name
from bashcheck.tables import (
    POST50_OPTIONS,
    POST50_SHOPT,
    POST50_TRANSFORMS,
    POST50_VARIABLES,
)
from bashcheck.rules.base import Finding, Outcome, Rule

TRANSFORM = re.compile(
    r"^\$\{[A-Za-z_][A-Za-z0-9_]*(\[[^\]]*\])?@([A-Za-z])\}$"
)
STRICT_MODE = ["set", "-Eeuo", "pipefail"]


def _expansion_findings(tree) -> list[Finding]:
    """A later variable or an `@` transform in an expansion."""
    findings = []
    for part, _ in tree.parts():
        if part.kind != "param":
            continue
        name = param_name(part)
        if name in POST50_VARIABLES:
            findings.append(
                Finding(
                    part.line,
                    part.col,
                    f"`{name}` needs a Bash newer than 5.0",
                )
            )
        m = TRANSFORM.match(part.text)
        if m and m.group(2) in POST50_TRANSFORMS:
            findings.append(
                Finding(
                    part.line,
                    part.col,
                    f"`@{m.group(2)}` needs a Bash newer than 5.0",
                )
            )
    return findings


def _assignment_findings(tree) -> list[Finding]:
    return [
        Finding(
            word.line,
            word.col,
            f"`{assigned_name(word)}` needs a Bash newer than 5.0",
        )
        for node in tree.walk()
        for word in assignment_words(node)
        if assigned_name(word) in POST50_VARIABLES
    ]


def _command_findings(node) -> list[Finding]:
    """A `shopt` name or a command option that needs a Bash newer than 5.0."""
    findings = []
    name, args = effective_command(node)
    if name == "shopt":
        findings += [
            Finding(
                a.line,
                a.col,
                f"`shopt {literal(a)}` needs a Bash newer than 5.0",
            )
            for a in args
            if literal(a) in POST50_SHOPT
        ]
    for letter in POST50_OPTIONS.get(name, ()):
        findings += [
            Finding(
                a.line,
                a.col,
                f"`{name} -{letter}` needs a Bash newer than 5.0",
            )
            for a in args
            if has_short_option(a, letter)
        ]
    return findings


class Ver001(Rule):
    """No syntax, builtin option, special variable or `shopt` introduced after Bash 5.0."""

    id = "BSH-VER-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Report anything that needs a Bash newer than 5.0: later
        variables, `@` transforms, `shopt` names and command options,
        each found in an expansion, an assignment or a command.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = _expansion_findings(tree) + _assignment_findings(tree)
        for node in (
            n for n in tree.walk() if n.kind == "simple" and n.words_
        ):
            findings += _command_findings(node)
        return Outcome(
            True, sorted(findings, key=lambda f: (f.line, f.column))
        )


def _strict_mode_index(body: list):
    """The index of the top-level `set -Eeuo pipefail`, or None."""
    return next(
        (
            index
            for index, node in enumerate(body)
            if node.kind == "simple"
            and not node.assigns
            and [word.text for word in node.words_] == STRICT_MODE
        ),
        None,
    )


def _guard_findings(
    source: SourceFile, body: list, index: int
) -> list[Finding]:
    """The statement after `set -Eeuo pipefail` must be the canonical version guard."""
    if index + 1 >= len(body):
        return [
            Finding(
                body[index].line,
                body[index].col,
                "the version guard does not follow `set -Eeuo pipefail`",
            )
        ]
    following = body[index + 1]
    if not matches(source, following, "version-guard"):
        return [
            Finding(
                following.line,
                following.col,
                "this is not the canonical version guard",
            )
        ]
    return []


class Ver002(Rule):
    """The first command after `set -Eeuo pipefail` is the canonical version guard."""

    id = "BSH-VER-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-VER-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        body = tree.script.body
        index = _strict_mode_index(body)
        if index is None:
            return Outcome()
        return Outcome(True, _guard_findings(source, body, index))
