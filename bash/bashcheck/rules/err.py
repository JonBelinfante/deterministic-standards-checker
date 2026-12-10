# python-kind: library
"""ERR: failure handling (ERR-001 to ERR-004)."""
from __future__ import annotations

__all__ = ["Err001", "Err002", "Err003", "Err004", "STRICT_MODE"]

import re

from bashcheck.commands import calls, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.err_shared import (
    _SIMPLE,
    misplaced_additions,
    tampering,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_simple,
    has_command_substitution,
    next_statement,
    words_of,
)


# An addition to CLEANUP_PATHS, with the expanded name captured.
_CLEANUP_ADDITION = re.compile(
    r'CLEANUP_PATHS\+=\(\s*"\$\{(.*)\}"\s*\)', re.DOTALL
)

_PLUS_OPTIONS = re.compile(r"\+[A-Za-z]+")

_EXPANDED_NAME = re.compile(r"\$\{?(\w+)")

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


def _adds_for_cleanup(text: str, name: str) -> bool:
    """Whether an assignment adds a variable to CLEANUP_PATHS.

    Args:
        text: The assignment.
        name: The variable's name.

    Returns:
        True if it does.
    """
    found = _CLEANUP_ADDITION.fullmatch(text)
    return found is not None and found[1] == name


def _whole_statement(holder: Node) -> Node:
    """Give the statement that a command is the first part of.

    In `tmp="$(mktemp)" || die`, it is the whole `||` list: the append
    follows that, not the `die`.

    Args:
        holder: The command.

    Returns:
        The `||` or `&&` list that starts with it, or the command.
    """
    parent = holder.parent
    if parent is not None and parent.kind == "andor" and (
        parent.items[0] is holder
    ):
        return parent
    return holder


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
    follower = next_statement(_whole_statement(holder))
    if follower is None or not any(
        _adds_for_cleanup(follow.text, name)
        for follow in assignment_words(follower)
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
        placed = misplaced_additions(tree) + tampering(tree)
        outcome.applicable = outcome.applicable or bool(placed)
        outcome.findings += placed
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
