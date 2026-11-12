"""FUN: functions (FUN-001 to FUN-003)."""
from __future__ import annotations

import re
from typing import Optional

from ..commands import calls, command_name
from ..config import Thresholds
from ..header import header_of
from ..outline import Node, Outline, Part
from ..sources import SourceFile
from ..statements import assignment_words, iter_parts
from ..tables import BUILTINS, PORTABILITY_COMMANDS
from .base import Finding, Outcome, Rule, TreeRule

POSITIONAL = re.compile(r"^\$\{?[#!]?([0-9]+)")


def positional_uses(fn: Node) -> list[tuple[Part, Optional[int], bool]]:
    """(part, parameter number or None for `$#`/`$*`, inside the value of a `local name=` assignment) for each use of a
    positional parameter in a function, not counting functions nested inside it."""
    found = []

    def visit(node: Node, own: bool) -> None:
        if node.kind == "function" and node is not fn:
            return
        local_values = set()
        if node.kind == "simple" and command_name(node) == "local":
            local_values = {id(w) for w in assignment_words(node)}
        for word in node.words():
            for part in iter_parts(word.parts):
                if part.kind != "param":
                    continue
                m = POSITIONAL.match(part.text)
                if m and m.group(1) != "0":
                    found.append((part, int(m.group(1)), id(word) in local_values))
                elif part.text in ("$#", "${#}", "$*", "${*}"):
                    found.append((part, None, id(word) in local_values))
        for child in node.children():
            visit(child, own)
        for statements in node.substitutions():
            for inner in statements:
                visit(inner, own)

    visit(fn, True)
    return found


class Fun001(TreeRule):
    """Inside a function, positional parameters appear only on the right of a `local name=` assignment."""

    id = "BSH-FUN-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for fn in (n for n in tree.walk() if n.kind == "function"):
            outcome.applicable = True
            if fn.name == "main":
                continue
            for part, _, in_local in positional_uses(fn):
                if not in_local:
                    outcome.findings.append(Finding(part.line, part.col, f"`{part.text}` is read outside a `local name=` assignment in `{fn.name}`"))
            for node in calls(fn):
                if command_name(node) == "shift":
                    outcome.findings.append(Finding(node.line, node.col, f"`shift` is only for the argument loop in `main`, not `{fn.name}`"))
        return outcome


class Fun002(TreeRule):
    """A function has at most `max_function_params` positional parameters."""

    id = "BSH-FUN-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for fn in (n for n in tree.walk() if n.kind == "function"):
            outcome.applicable = True
            count = max([n for _, n, _ in positional_uses(fn) if n is not None], default=0)
            if count > config.max_function_params:
                outcome.findings.append(Finding(fn.line, fn.col, f"`{fn.name}` takes {count} parameters; the limit is {config.max_function_params}"))
        return outcome


class Fun003(TreeRule):
    """A function is not named after a Bash builtin, a command in the portability table, or a `Requires:` command."""

    id = "BSH-FUN-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        required = set(header_of(source).requires or [])
        outcome = Outcome()
        for fn in (n for n in tree.walk() if n.kind == "function"):
            outcome.applicable = True
            if fn.name in BUILTINS or fn.name in PORTABILITY_COMMANDS or fn.name in required:
                outcome.findings.append(Finding(fn.line, fn.col, f"`{fn.name}` hides the command of the same name"))
        return outcome
