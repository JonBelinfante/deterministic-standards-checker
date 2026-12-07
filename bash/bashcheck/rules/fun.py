# python-kind: library
"""FUN: functions (FUN-001 to FUN-004)."""
from __future__ import annotations

__all__ = [
    "Fun001",
    "Fun002",
    "Fun003",
    "Fun004",
    "POSITIONAL",
    "positional_uses",
]

import re

from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.effects import (
    direct_effects,
    local_calls,
    local_functions,
    reached_effects,
)
from bashcheck.header import header_of
from bashcheck.names import read_verb
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import assignment_words, iter_parts
from bashcheck.tables import BUILTINS, PORTABILITY_COMMANDS

_FUNCTION = "function"

POSITIONAL = re.compile(r"^\$\{?[#!]?([0-9]+)")


def positional_uses(fn: Node) -> list[tuple[Part, int | None, bool]]:
    """Each use of a positional parameter in a function.

    (part, parameter number or None for `$#`/`$*`, inside the value of a
    `local name=` assignment) for each use of a positional parameter in
    a function, not counting functions nested inside it.

    Args:
        fn: The function statement.

    Returns:
        The (part, number or None, inside a `local name=` value) of
        each.
    """
    found: list[tuple[Part, int | None, bool]] = []
    _collect_uses(fn, fn, found)
    return found


def _collect_uses(
    node: Node, fn: Node, found: list[tuple[Part, int | None, bool]]
) -> None:
    """Add the positional uses of a node and of everything under it.

    Add the positional uses of a node and of everything under it,
    leaving out functions nested inside `fn`.

    Args:
        node: The node.
        fn: The function; others nested in it are left out.
        found: The uses, added to in place.
    """
    if node.kind == _FUNCTION and node is not fn:
        return
    found += _uses_in(node)
    for child in node.children():
        _collect_uses(child, fn, found)
    for statements in node.substitutions():
        for inner in statements:
            _collect_uses(inner, fn, found)


def _uses_in(node: Node) -> list[tuple[Part, int | None, bool]]:
    """The positional parameters among the words of one node.

    The positional parameters among the words of one node.

    Args:
        node: The statement.

    Returns:
        The uses.
    """
    local_values = set()
    if node.kind == "simple" and command_name(node) == "local":
        local_values = {id(assigned) for assigned in assignment_words(node)}
    found = []
    for word in node.words():
        for part in iter_parts(word.parts):
            number = _positional_number(part)
            if number is not None:
                found.append((part, number[0], id(word) in local_values))
    return found


def _positional_number(part: Part):
    """Read a part as a positional parameter.

    (the parameter number, or None for `$#` and `$*`) when the part is a
    positional parameter; None otherwise.

    Args:
        part: The part of a word.

    Returns:
        The number (None for `$#` and `$*`) in a tuple, or None.
    """
    if part.kind != "param":
        return None
    match = POSITIONAL.match(part.text)
    if match and match.group(1) != "0":
        return (int(match.group(1)),)
    if part.text in ("$#", "${#}", "$*", "${*}"):
        return (None,)
    return None


def _function_findings(fn: Node) -> list[Finding]:
    """Stray positional reads and any `shift` in a function.

    A positional parameter read outside a `local name=` assignment, and
    any `shift`.

    Args:
        fn: The function statement.

    Returns:
        The findings.
    """
    found = [
        Finding(
            part.line,
            part.col,
            f"`{part.text}` is read outside a `local name=` "
            f"assignment in `{fn.name}`",
        )
        for part, _, in_local in positional_uses(fn)
        if not in_local
    ]
    found += [
        Finding(
            node.line,
            node.col,
            "`shift` is only for the argument loop in `main`, not "
            f"`{fn.name}`",
        )
        for node in calls(fn)
        if command_name(node) == "shift"
    ]
    return found


class Fun001(TreeRule):
    """Positional parameters appear only in `local name=` values.

    Inside a function, positional parameters appear only on the right of
    a `local name=` assignment.
    """

    rule_id = "BSH-FUN-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FUN-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for fn in (node for node in tree.walk() if node.kind == _FUNCTION):
            outcome.applicable = True
            if fn.name != "main":
                outcome.findings += _function_findings(fn)
        return outcome


class Fun002(TreeRule):
    """A function has at most `max_function_params` parameters.

    A function has at most `max_function_params` positional parameters.
    """

    rule_id = "BSH-FUN-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FUN-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for fn in (found for found in tree.walk() if found.kind == _FUNCTION):
            outcome.applicable = True
            count = max(
                [
                    found
                    for _, found, _ in positional_uses(fn)
                    if found is not None
                ],
                default=0,
            )
            limit = config.constructs.max_function_params
            if count > limit:
                outcome.findings.append(
                    Finding(
                        fn.line,
                        fn.col,
                        f"`{fn.name}` takes {count} parameters; "
                        f"the limit is {limit}",
                    )
                )
        return outcome


class Fun003(TreeRule):
    """A function is not named after a command.

    A function is not named after a Bash builtin, a command in the
    portability table, or a `Requires:` command.
    """

    rule_id = "BSH-FUN-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FUN-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        required = set(header_of(source).requires or [])
        outcome = Outcome()
        for fn in (node for node in tree.walk() if node.kind == _FUNCTION):
            outcome.applicable = True
            if (
                fn.name in BUILTINS
                or fn.name in PORTABILITY_COMMANDS
                or fn.name in required
            ):
                outcome.findings.append(
                    Finding(
                        fn.line,
                        fn.col,
                        f"`{fn.name}` hides the command of the same name",
                    )
                )
        return outcome


class Fun004(TreeRule):
    """A function with a read verb does nothing destructive.

    A function named with a read verb does not delete, stop a process or
    run code it cannot see.
    """

    rule_id = "BSH-FUN-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FUN-004.

        Report the commands in a read-verb function that delete, stop or
        run unseen code, and each call from it to a function of the file
        that does (at any depth). A called read-verb function is judged
        on its own.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """

        functions = local_functions(tree)
        outcome = Outcome()
        for name, fn in functions.items():
            verb = read_verb(name)
            if verb is None:
                continue
            outcome.applicable = True
            opening = f"`{name}` starts with the read verb `{verb}` but "
            outcome.findings += _direct_findings(opening, fn)
            outcome.findings += _call_findings(opening, name, fn, functions)
        return outcome


def _direct_findings(opening: str, fn: Node) -> list[Finding]:
    """A finding for each effect in the body of a read-verb function.

    Args:
        opening: The start of each message.
        fn: The function.

    Returns:
        The findings.
    """
    return [
        Finding(
            effect.node.line,
            effect.node.col,
            f"{opening}{effect.kind}: `{effect.what}`",
        )
        for effect in direct_effects(fn)
    ]


def _call_findings(
    opening: str, name: str, fn: Node, functions: dict[str, Node]
) -> list[Finding]:
    """A finding for each call that reaches an effect.

    Args:
        opening: The start of each message.
        name: The function's name.
        fn: The function.
        functions: The functions of the file, by name.

    Returns:
        The findings.
    """
    findings = []
    for node, callee in local_calls(fn, functions):
        if read_verb(callee) is not None:
            continue
        reached = reached_effects(callee, functions, frozenset({name}))
        if reached:
            findings.append(
                Finding(
                    node.line,
                    node.col,
                    f"{opening}calls `{callee}`, which "
                    f"{reached[0].kind}: `{reached[0].what}`",
                )
            )
    return findings
