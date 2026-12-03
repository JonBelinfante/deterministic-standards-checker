# python-kind: library
"""The options a script accepts: the branches of the argument `case` in
`main`.

A branch is an option when one of its patterns starts with `-` and is
not one of the standard patterns (`-h`, `--help`, `--`, `-*`). It takes
a value when its body reads the next argument (`${2}`) or shifts by two.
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

from bashcheck.outline import CaseBranch, Node, Word

STANDARD_PATTERNS = ("-h", "--help", "--", "-*", "*")
_SECOND = re.compile(r"\$\{?2\b")


class OptionBranch(NamedTuple):
    case: Node
    branch: CaseBranch
    patterns: list[str]  # the option spellings in this branch
    takes_value: bool


def branch_text(branch: CaseBranch) -> str:
    out = []
    for stmt in branch.body:
        for node in stmt.walk():
            for word in node.words():
                out.append(word.text)
    return " ".join(out)


def option_branches(main: Node) -> list[OptionBranch]:
    """The option branches of the `case` statements anywhere in the function `main` (not in nested calls)."""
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
    """A `case` branch with option patterns (not `-h`, `--` and the like), and whether it takes a value."""
    options = [
        pattern
        for pattern in (pattern.text for pattern in branch.patterns)
        if pattern.startswith("-") and pattern not in STANDARD_PATTERNS
    ]
    if not options:
        return None
    text = branch_text(branch)
    takes = bool(_SECOND.search(text)) or bool(re.search(r"\bshift 2\b", text))
    return OptionBranch(node, branch, options, takes)


def argument_case(main: Node):
    """The `case` in `main` that reads the first argument (`case "${1}" in` or `case "${1:-}" in`), or None."""
    for node in main.walk():
        if node.kind == "case" and node.subject.text in ('"${1}"', '"${1:-}"'):
            return node
    return None
