# python-kind: library
"""ERR: suppressed failures and cleanup (ERR-005 to ERR-007)."""
from __future__ import annotations

__all__ = ["Err005", "Err006", "Err007"]

import re

from bashcheck.commands import (
    calls,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree
from bashcheck.libraries import imports_runtime
from bashcheck.outline.document import Outline
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.err_shared import _SIMPLE
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    expansions,
    words_of,
)


def _recursive(args: list[Word]) -> bool:
    return any(
        has_short_option(word, "r")
        or has_short_option(word, "R")
        or literal(word) == "--recursive"
        for word in args
    )


def _operands(args: list[Word]) -> list[Word]:
    """The arguments that are not options.

    The arguments that are not options: everything after `--`, and any
    word that does not start with `-`.

    Args:
        args: The arguments.

    Returns:
        Everything after `--`, and each word that does not start `-`.
    """
    operands, ended = [], False
    for word in args:
        text = literal(word)
        if not ended and text == "--":
            ended = True
        elif ended or text is None or not text.startswith("-"):
            operands.append(word)
    return operands


class Err005(TreeRule):
    """Recursive `rm` targets with a variable use `${var:?}`.

    `rm -r` and `rm -rf` targets that contain a variable must use
    `${var:?}`.
    """

    rule_id = "BSH-ERR-005"
    GUARDED = re.compile(
        r"""
        ^\$\{[A-Za-z_][A-Za-z0-9_]*    # `${name`
        (\[[@*]\])?                    # all the elements of an array
        :\?                            # stop if it is empty
        """,
        re.VERBOSE,
    )

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ERR-005.

        For each recursive `rm`, report an operand whose expansion can
        be empty. Only `${name:?message}` (or `${name[@]:?message}` for
        an array), which stops the script when it is empty, is accepted.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "rm" or not _recursive(args):
                continue
            outcome.applicable = True
            for operand in _operands(args):
                finding = self._unguarded(operand)
                if finding is not None:
                    outcome.findings.append(finding)
        return outcome

    def _unguarded(self, operand) -> Finding | None:
        """The first expansion in an operand that can be empty.

        The first expansion in an operand that is not written
        `${name:?message}`.

        Args:
            operand: The operand word.

        Returns:
            A finding for it, or None.
        """
        for part in expansions(operand):
            if not self.GUARDED.match(part.text):
                return Finding(
                    part.line,
                    part.col,
                    f"`{part.text}` can be empty; write "
                    f"`${{name:?message}}` so `rm -r` cannot reach "
                    "`/`",
                )
        return None


class Err006(TreeRule):
    """No `|| true` or `|| :`.

    Tolerated failures use an explicit `if`.
    """

    rule_id = "BSH-ERR-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ERR-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "andor":
                continue
            for index, op in enumerate(node.ops):
                if op != "||":
                    continue
                outcome.applicable = True
                item = node.items[index + 1]
                if (
                    item.kind == _SIMPLE
                    and not item.assigns
                    and words_of(item) in (["true"], [":"])
                ):
                    outcome.findings.append(
                        Finding(
                            item.line,
                            item.col,
                            f"`|| {item.words_[0].text}` hides a failure",
                        )
                    )
        return outcome


def _declares(node) -> bool:
    return node.kind == _SIMPLE and any(
        assigned_name(word) == "CLEANUP_PATHS"
        for word in assignment_words(node)
    )


class Err007(Rule):
    """`CLEANUP_PATHS` is declared at the top as an empty array.

    `CLEANUP_PATHS` is declared at the top as `declare -a
    CLEANUP_PATHS=()`.
    """

    rule_id = "BSH-ERR-007"
    DECLARATION = ("declare", "-a", "CLEANUP_PATHS=()")

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-ERR-007.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        if imports_runtime(tree):
            return Outcome(
                True,
                [
                    Finding(
                        node.line,
                        node.col,
                        "CLEANUP_PATHS belongs to runtime.sh; do "
                        "not declare it",
                    )
                    for node in tree.script.body
                    if _declares(node)
                ],
            )
        return Outcome(True, self._declaration_findings(tree))

    def _declaration_findings(self, tree) -> list[Finding]:
        """Check the first top-level assignment of `CLEANUP_PATHS`.

        The first top-level statement that assigns `CLEANUP_PATHS` is
        the canonical declaration, or there is none.

        Args:
            tree: The parsed script.

        Returns:
            A finding when it is not the canonical declaration.
        """
        for node in tree.script.body:
            if _declares(node):
                if (
                    words_of(node) == list(self.DECLARATION)
                    and not node.assigns
                ):
                    return []
                return [
                    Finding(
                        node.line,
                        node.col,
                        "CLEANUP_PATHS is not declared as "
                        "`declare -a CLEANUP_PATHS=()`",
                    )
                ]
        return [
            Finding(1, 1, "CLEANUP_PATHS is not declared at the top level")
        ]
