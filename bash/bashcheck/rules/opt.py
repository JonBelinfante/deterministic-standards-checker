# python-kind: library
"""OPT: shell options (OPT-001 to OPT-004)."""
from __future__ import annotations

__all__ = [
    "ALLOWED_SHOPT",
    "Opt001",
    "Opt002",
    "Opt003",
    "Opt004",
    "STRICT_MODE",
]

from typing import Iterable

from bashcheck.blocks import is_version_guard
from bashcheck.commands import calls, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.header import header_of
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import CommandRule, Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of

_SHOPT = "shopt"
_SET_OPTION = "-s"
_INHERIT_ERREXIT = "inherit_errexit"

STRICT_MODE = ["set", "-Eeuo", "pipefail"]
ALLOWED_SHOPT = (_INHERIT_ERREXIT, "nullglob")


def _guard_index(source: SourceFile, body):
    for index, node in enumerate(body):
        if is_version_guard(node):
            return index
    return None


class Opt001(TreeRule):
    """`set` appears once, as `set -Eeuo pipefail`."""

    rule_id = "BSH-OPT-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-OPT-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        seen_strict = False
        for node in calls(tree):
            if effective_command(node)[0] != "set":
                continue
            outcome.applicable = True
            if words_of(node) == STRICT_MODE:
                if seen_strict:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "`set -Eeuo pipefail` appears more than once",
                        )
                    )
                seen_strict = True
            else:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        "the only `set` is `set -Eeuo pipefail`",
                    )
                )
        return outcome


class Opt002(CommandRule):
    """`shopt` only sets `inherit_errexit` or `nullglob`.

    The permitted lines are `shopt -s inherit_errexit` and `shopt -s
    nullglob`.
    """

    rule_id = "BSH-OPT-002"
    commands = (_SHOPT,)
    external = False  # `shopt` is a builtin

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-OPT-002.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        texts = [literal(arg) for arg in args]
        names = [text for text in texts[1:] if text is not None]
        if (
            texts[:1] != [_SET_OPTION]
            or not names
            or any(text not in ALLOWED_SHOPT for text in texts[1:])
        ):
            yield Finding(
                node.line,
                node.col,
                "`shopt` is only for `-s inherit_errexit` and `-s nullglob`",
            )


def _without_guard(tree) -> list[Finding]:
    has_it = any(
        words_of(node)[:3] == [_SHOPT, _SET_OPTION, _INHERIT_ERREXIT]
        for node in calls(tree)
    )
    return (
        []
        if has_it
        else [Finding(1, 1, "`shopt -s inherit_errexit` is missing")]
    )


def _after_guard(body: list[Node], guard: int) -> list[Finding]:
    following = body[guard + 1] if guard + 1 < len(body) else None
    if following is not None and words_of(following) == [
        _SHOPT,
        _SET_OPTION,
        _INHERIT_ERREXIT,
    ]:
        return []
    where = following or body[guard]
    return [
        Finding(
            where.line,
            where.col,
            "`shopt -s inherit_errexit` does not follow the version guard",
        )
    ]


class Opt003(Rule):
    """Executables set `inherit_errexit` after the version guard."""

    rule_id = "BSH-OPT-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge where `inherit_errexit` is set.

        An executable has `shopt -s inherit_errexit` straight after the
        version guard, or anywhere in the file when it has no guard.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if (
            tree is None
            or header_of(source).kind == "library"
            or not tree.script.body
        ):
            return Outcome()
        body = tree.script.body
        guard = _guard_index(source, body)
        if guard is None:
            return Outcome(True, _without_guard(tree))
        return Outcome(True, _after_guard(body, guard))


class Opt004(TreeRule):
    """No `alias`."""

    rule_id = "BSH-OPT-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-OPT-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            outcome.applicable = True
            if effective_command(node)[0] == "alias":
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        "`alias` is not allowed; write a function",
                    )
                )
        return outcome
