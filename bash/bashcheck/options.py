# python-kind: library
"""The options a script accepts: the `case` branches in `main`.

A branch of the argument `case` is an option when one of its patterns
starts with `-` and is not one of the standard patterns (`-h`, `--help`,
`--`, `-*`). It takes a value when its body reads the next argument
(`${2}`) or shifts by two.
"""
from __future__ import annotations

__all__ = [
    "OptionBranch",
    "STANDARD_PATTERNS",
    "argument_case",
    "branch_text",
    "option_branches",
]

import re
from typing import NamedTuple

from bashcheck.outline.nodes import CaseBranch, Node

STANDARD_PATTERNS = ("-h", "--help", "--", "-*", "*")
_SECOND = re.compile(r"\$\{?2\b")
_SHIFT_TWO = re.compile(r"\bshift 2\b")


class OptionBranch(NamedTuple):
    """A branch of a `case` that accepts options.

    Attributes:
        case: The `case` statement.
        branch: The branch.
        patterns: The option spellings in this branch.
        takes_value: Whether the option takes a value.
    """

    case: Node
    branch: CaseBranch
    patterns: list[str]  # the option spellings in this branch
    takes_value: bool


def branch_text(branch: CaseBranch) -> str:
    """Give the text of the words in a branch.

    Args:
        branch: The `case` branch.

    Returns:
        The words joined by spaces.
    """
    out: list[str] = []
    for stmt in branch.body:
        for node in stmt.walk():
            out.extend(word.text for word in node.words())
    return " ".join(out)


def option_branches(main: Node) -> list[OptionBranch]:
    """Find the option branches of the `case` statements in `main`.

    Nested calls are not followed.

    Args:
        main: The function `main`.

    Returns:
        The branches.
    """
    found = []
    for node in main.walk():
        if node.kind != "case":
            continue
        for branch in node.branches:
            option_branch = _option_branch(node, branch)
            if option_branch is not None:
                found.append(option_branch)
    return found


def _option_branch(node: Node, branch) -> OptionBranch | None:
    """Read one `case` branch as an option branch.

    Its patterns must be options other than `-h`, `--` and the like.

    Args:
        node: The `case` statement.
        branch: The `case` branch.

    Returns:
        The option branch, or None.
    """
    options = [
        pattern
        for pattern in (pattern.text for pattern in branch.patterns)
        if pattern.startswith("-") and pattern not in STANDARD_PATTERNS
    ]
    if not options:
        return None
    text = branch_text(branch)
    takes = bool(_SECOND.search(text)) or bool(_SHIFT_TWO.search(text))
    return OptionBranch(node, branch, options, takes)


def argument_case(main: Node) -> Node | None:
    """Find the `case` in `main` that reads the first argument.

    It is `case "${1}" in` or `case "${1:-}" in`.

    Args:
        main: The function `main`.

    Returns:
        The statement, or None.
    """
    for node in main.walk():
        if node.kind == "case" and node.subject.text in ('"${1}"', '"${1:-}"'):
            return node
    return None
