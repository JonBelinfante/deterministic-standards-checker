# python-kind: library
"""CLI: option values and exit codes (CLI-004 and CLI-005)."""
from __future__ import annotations

__all__ = ["Cli004", "Cli005", "SECOND_ARGUMENT"]

import re

from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.header import header_of
from bashcheck.options import branch_text
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.cli_shared import (
    _DIE,
    _SIMPLE,
    _USAGE_STATUS,
    _argument_case_of,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_function,
    expansions,
    param_name,
)


_DIE_WORDS = 3

_DIGIT_RUN = re.compile(r"\d+")

_LOWEST_EXIT = 3

_HIGHEST_EXIT = 125

SECOND_ARGUMENT = re.compile(r"\$\{?2\b")


def _checks_a_value(node: Node | None) -> bool:
    """Whether a statement is the canonical value check.

    Whether a statement is the canonical value check, `(( $# >= 2 )) ||
    die 2 "message"`.

    Args:
        node: The statement.

    Returns:
        True for `(( $# >= 2 )) || die 2 "message"`.
    """
    if (
        node is None
        or node.kind != "andor"
        or node.ops != ["||"]
        or len(node.items) != 2
    ):
        return False
    test, fail = node.items
    return (
        test.kind == "arith"
        and test.text.strip() == "$# >= 2"
        and _dies_with_2(fail)
    )


def _dies_with_2(fail: Node) -> bool:
    """`die 2 "message"` with a literal message.

    Args:
        fail: The command to run on failure.

    Returns:
        True for that command.
    """
    return (
        fail.kind == _SIMPLE
        and len(fail.words_) == _DIE_WORDS
        and command_name(fail) == _DIE
        and fail.words_[1].text == _USAGE_STATUS
        and fail.words_[2].static_value() is not None
    )


class Cli004(Rule):
    """An option's value is checked to be present before it is read.

    An option that takes a value checks one is present before reading it
    (definition 10).
    """

    rule_id = "BSH-CLI-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        outcome = Outcome()
        for branch in case.branches:
            if not SECOND_ARGUMENT.search(branch_text(branch)):
                continue
            outcome.applicable = True
            first = branch.body[0] if branch.body else None
            if not _checks_a_value(first):
                where = first or branch
                outcome.findings.append(
                    Finding(
                        where.line,
                        where.col,
                        "the first line of this option is not `(( "
                        "$# >= 2 )) || die 2 '...'`",
                    )
                )
        return outcome


def _exit_constants(
    tree: Outline, listed: str, outcome: Outcome
) -> dict[str, str]:
    """The `readonly EXIT_*` constants, checking each as it is read.

    The `readonly EXIT_*` constants (name -> number). Bad values and
    codes missing from the header are findings.

    Args:
        tree: The parsed script.
        listed: The exit codes the header lists.
        outcome: The outcome, to which bad values and unlisted codes are
            added.

    Returns:
        A mapping of name to number.
    """
    constants = {}
    for node in tree.script.body:
        if node.kind != _SIMPLE or command_name(node) != "readonly":
            continue
        for word in assignment_words(node):
            name = assigned_name(word)
            if not name.startswith("EXIT_"):
                continue
            outcome.applicable = True
            number, found = _exit_value(word, name, listed)
            outcome.findings += found
            if number:
                constants[name] = number
    return constants


def _exit_value(
    word: Word, name: str, listed: str
) -> tuple[str, list[Finding]]:
    """The number of one `EXIT_*` assignment, and what is wrong with it.

    (the number, findings) for one `EXIT_*` assignment; the number is ""
    when it is not from 3 to 125.

    Args:
        word: The assignment word.
        name: The constant's name.
        listed: The exit codes the header lists.

    Returns:
        The number (empty if not from 3 to 125) and the findings.
    """
    value = word.static_value()
    number = value.split("=", 1)[1] if value and "=" in value else ""
    if not (number.isdigit() and _LOWEST_EXIT <= int(number) <= _HIGHEST_EXIT):
        return "", [
            Finding(
                word.line,
                word.col,
                f"`{name}` is a whole number from 3 to 125",
            )
        ]
    if number not in _DIGIT_RUN.findall(listed):
        return number, [
            Finding(
                word.line,
                word.col,
                f"exit code {number} is not listed in the header",
            )
        ]
    return number, []


def _exit_status_findings(
    node: Node, constants: dict[str, str]
) -> list[Finding]:
    """Check the status of an `exit` or `return`.

    An `exit` or `return` whose status is not 0, 1, 2 or an `EXIT_`
    constant (or `status` inside `die`).

    Args:
        node: The `exit` or `return`.
        constants: The `EXIT_` constants.

    Returns:
        The findings.
    """
    if len(node.words_) < 2:
        return []
    arg = node.words_[1]
    value = arg.static_value()
    if value in ("0", "1", _USAGE_STATUS) or _is_named_status(
        node, arg, value, constants
    ):
        return []
    return [
        Finding(
            arg.line,
            arg.col,
            f"`{command_name(node)} {arg.text}` is not 0, 1, 2 or "
            "an `EXIT_` constant",
        )
    ]


def _is_named_status(
    node: Node, arg: Word, value: str | None, constants: dict[str, str]
) -> bool:
    """The status is one `EXIT_` constant, or `status` inside `die`.

    Args:
        node: The `exit` or `return`.
        arg: Its status argument.
        value: The literal value of the argument.
        constants: The `EXIT_` constants.

    Returns:
        True when it is.
    """
    names = [param_name(name) for name in expansions(arg)]
    return (
        value is None
        and len(names) == 1
        and (
            names[0] in constants
            or (names[0] == "status" and enclosing_function(node) == _DIE)
        )
    )


class Cli005(TreeRule):
    """Exit codes are 0, 1, 2 and listed `EXIT_<NAME>` constants.

    Exit codes: 0, 1, 2, and `readonly EXIT_<NAME>` constants from 3 to
    125 listed in the header.
    """

    rule_id = "BSH-CLI-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CLI-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        header = header_of(source)
        listed = (
            header.field("Exit codes").value
            if header.field("Exit codes")
            else ""
        )
        outcome = Outcome()
        constants = _exit_constants(tree, listed, outcome)
        for node in calls(tree):
            if command_name(node) in ("exit", "return"):
                outcome.applicable = True
                outcome.findings += _exit_status_findings(node, constants)
        return outcome
