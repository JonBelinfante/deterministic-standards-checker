# python-kind: library
"""ERR: failure handling (ERR-001 to ERR-007)."""
from __future__ import annotations

__all__ = [
    "Err001",
    "Err002",
    "Err003",
    "Err004",
    "Err005",
    "Err006",
    "Err007",
    "STRICT_MODE",
]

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
from bashcheck.outline import Node, Outline, Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_simple,
    expansions,
    has_command_substitution,
    next_statement,
    words_of,
)

_PLUS_OPTIONS = re.compile(r"\+[A-Za-z]+")
_EXPANDED_NAME = re.compile(r"\$\{?(\w+)")

_SIMPLE = "simple"

STRICT_MODE = ["set", "-Eeuo", "pipefail"]


class Err001(Rule):
    """An executable's first command is exactly `set -Eeuo pipefail`."""

    rule_id = "BSH-ERR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-ERR-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        first = tree.script.body[0]
        if (
            first.kind == _SIMPLE
            and not first.assigns
            and not first.redirs
            and words_of(first) == STRICT_MODE
        ):
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    first.line,
                    first.col,
                    "the first command is not `set -Eeuo pipefail`",
                )
            ],
        )


def _strict_off(node: Node, texts: list[str | None]) -> list[Finding]:
    """The options of one `set` command that turn strict mode off.

    Args:
        node: The `set` command.
        texts: The literal text of its arguments.

    Returns:
        The findings.
    """
    found = []
    for index, text in enumerate(texts):
        if text == "--":
            break  # what follows are positional parameters, not options
        if text is None or not text.startswith("+") or text.startswith("++"):
            continue
        found += _off_option(node, texts, index, text)
    return found


def _off_option(
    node: Node, texts: list[str | None], index: int, text: str
) -> list[Finding]:
    if text == "+o":
        if index + 1 < len(texts) and texts[index + 1] in (
            "pipefail",
            "errexit",
            "nounset",
        ):
            return [
                Finding(
                    node.line,
                    node.col,
                    f"`set +o {texts[index + 1]}` turns strict mode off",
                )
            ]
        return []
    if _PLUS_OPTIONS.fullmatch(text) and set(text[1:]) & {"e", "u"}:
        return [
            Finding(node.line, node.col, f"`set {text}` turns strict mode off")
        ]
    return []


class Err002(Rule):
    """No `set +e`, `set +u` or `set +o pipefail` anywhere."""

    rule_id = "BSH-ERR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-ERR-002.

        Report each `set +e`, `set +u`, `set +eu` and `set +o
        errexit|nounset|pipefail`, which turn strict mode off. Words
        after `--` are positional parameters and are skipped.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        for node in calls(tree):
            name, args = effective_command(node)
            if name == "set":
                findings += _strict_off(node, [literal(word) for word in args])
        return Outcome(True, findings)


class Err003(TreeRule):
    """Declare and assign separately for a command substitution.

    Declare and assign separately when assigning from a command
    substitution.
    """

    rule_id = "BSH-ERR-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ERR-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if (
                node.kind != _SIMPLE
                or not node.words_
                or node.words_[0].text
                not in ("local", "declare", "typeset", "readonly", "export")
            ):
                continue
            outcome.applicable = True
            outcome.findings += [
                Finding(
                    word.line,
                    word.col,
                    f"`{node.words_[0].text}` hides the status of the "
                    "command substitution; "
                    f"declare `{assigned_name(word)}` "
                    "first, then assign",
                )
                for word in assignment_words(node)
                if has_command_substitution(word)
            ]
        return outcome


def _judge_mktemp(node: Node, made: set[str]) -> list[Finding]:
    """Check that one `mktemp` result is stored and marked for cleanup.

    One `mktemp`: stored in a variable, and that variable appended to
    `CLEANUP_PATHS` on the next line.

    Args:
        node: The `mktemp` command.
        made: The names that hold a `mktemp` result, added to here.

    Returns:
        The findings.
    """
    holder = enclosing_simple(node)
    word = _word_holding(holder, node) if holder is not None else None
    if word is None:
        return [
            Finding(
                node.line,
                node.col,
                "the result of `mktemp` is not stored in a variable",
            )
        ]
    name = assigned_name(word)
    if name == "RUN_LOG":
        return []  # the run log is kept, not cleaned up (OBS-001)
    made.add(name)
    follower = next_statement(holder)
    pattern = rf'CLEANUP_PATHS\+=\(\s*"\$\{{{re.escape(name)}\}}"\s*\)'
    if follower is None or not any(
        re.fullmatch(pattern, follow.text) for follow in follower.assigns
    ):
        return [
            Finding(
                holder.line,
                holder.col,
                f"`{name}` is not added to CLEANUP_PATHS on the next line",
            )
        ]
    return []


def _stray_additions(tree: Outline, made: set[str]) -> list[Finding]:
    """Additions to `CLEANUP_PATHS` that are not `mktemp` results.

    An addition to `CLEANUP_PATHS` of something that is not the result
    of a `mktemp`.

    Args:
        tree: The parsed script.
        made: The names that hold a `mktemp` result.

    Returns:
        The findings.
    """
    assigned = []
    for node in tree.walk():
        assigned += [(node, word) for word in getattr(node, "assigns", ())]
    return [
        Finding(
            node.line,
            node.col,
            "only the result of a `mktemp` is added to CLEANUP_PATHS",
        )
        for node, word in assigned
        if word.text.startswith("CLEANUP_PATHS+=")
        and not made.intersection(_EXPANDED_NAME.findall(word.text))
    ]


class Err004(TreeRule):
    """Every `mktemp` result is marked for cleanup, and nothing else.

    Every result of `mktemp` is appended to `CLEANUP_PATHS` straight
    away, and nothing else is.
    """

    rule_id = "BSH-ERR-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ERR-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        made: set[str] = (
            set()
        )  # the variables that hold the result of a `mktemp`
        for node in calls(tree):
            if effective_command(node)[0] != "mktemp":
                continue
            outcome.applicable = True
            outcome.findings += _judge_mktemp(node, made)
        stray = _stray_additions(tree, made)
        outcome.applicable = outcome.applicable or bool(stray)
        outcome.findings += stray
        return outcome


def _word_holding(holder, node):
    """The assignment word of a statement that contains this command.

    The assignment word of a statement that contains this command, or
    None.

    Args:
        holder: The enclosing statement.
        node: The command.

    Returns:
        The word, or None.
    """
    for word in assignment_words(holder):
        last_line = word.line + word.text.count("\n")
        if word.line == last_line:
            inside = (
                node.line == word.line
                and word.col
                < node.col
                < word.col + len(word.text.encode("utf-8"))
            )
        else:
            inside = word.line <= node.line <= last_line
        if inside:
            return word
    return None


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
