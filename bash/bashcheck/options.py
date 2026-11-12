"""The options a script accepts: the branches of the argument `case` in `main`.

A branch is an option when one of its patterns starts with `-` and is not one of the standard patterns
(`-h`, `--help`, `--`, `-*`). It takes a value when its body reads the next argument (`${2}`) or shifts by two.
"""
from __future__ import annotations

import re
from typing import NamedTuple

from .outline import CaseBranch, Node, Word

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
        for n in stmt.walk():
            for w in n.words():
                out.append(w.text)
    return " ".join(out)


def option_branches(main: Node) -> list[OptionBranch]:
    """The option branches of the `case` statements anywhere in the function `main` (not in nested calls)."""
    found = []
    for node in main.walk():
        if node.kind != "case":
            continue
        for branch in node.branches:
            patterns = [p.text for p in branch.patterns]
            options = [p for p in patterns if p.startswith("-") and p not in STANDARD_PATTERNS]
            if not options:
                continue
            text = branch_text(branch)
            takes = bool(_SECOND.search(text)) or bool(re.search(r"\bshift 2\b", text))
            found.append(OptionBranch(node, branch, options, takes))
    return found


def argument_case(main: Node):
    """The `case` in `main` that reads the first argument (`case "${1}" in` or `case "${1:-}" in`), or None."""
    for node in main.walk():
        if node.kind == "case" and node.subject.text in ('"${1}"', '"${1:-}"'):
            return node
    return None
