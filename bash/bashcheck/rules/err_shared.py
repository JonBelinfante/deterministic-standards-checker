# python-kind: library
"""ERR: what the modules of the family's rules share.

It holds the judgement of where CLEANUP_PATHS is changed, and how
(ERR-004). The EXIT trap removes what is in `CLEANUP_PATHS` in the main
shell. An addition made in another shell (a subshell, a command
substitution, a pipeline stage or a background job) is lost when that
shell ends, and a path that is unset or overwritten is never removed
(Bash decision 029).
"""
from __future__ import annotations

__all__ = ["_SIMPLE", "misplaced_additions", "tampering"]

import re

from bashcheck.commands import calls, effective_command, literal
from bashcheck.outline.document import Outline
from bashcheck.outline.kinds import FUNCTION
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding
from bashcheck.statements import assignment_words

_SIMPLE = "simple"
# Where a statement runs in another shell than the main one.
_OTHER_SHELLS = ("subshell", "pipeline", _SIMPLE)
_ADDITION = re.compile(r"CLEANUP_PATHS\+=")
_OVERWRITE = re.compile(r"CLEANUP_PATHS(\[[^\]]*\])?=")
_DECLARATION = "CLEANUP_PATHS=()"


def _in_other_shell(node: Node) -> bool:
    """Say whether a statement runs in another shell than the main one.

    That is so inside a subshell, a pipeline, a background job or a
    command substitution (a node inside a word of a simple command). A
    function body is judged by where it is called, not here.

    Args:
        node: The statement.

    Returns:
        True if it does.
    """
    child = node
    ancestor = node.parent
    while ancestor is not None:
        if child.background or ancestor.kind in _OTHER_SHELLS:
            return True
        if ancestor.kind == FUNCTION:
            return False
        child, ancestor = ancestor, ancestor.parent
    return child.background


def _function_of(node: Node) -> str | None:
    """Name the function that holds a statement.

    Args:
        node: The statement.

    Returns:
        The name, or None at the top level.
    """
    ancestor = node.parent
    while ancestor is not None and ancestor.kind != FUNCTION:
        ancestor = ancestor.parent
    return ancestor.name if ancestor is not None else None


def _additions(tree: Outline) -> list[Node]:
    """Find the statements that add to CLEANUP_PATHS.

    Args:
        tree: The parsed script.

    Returns:
        The statements.
    """
    return [
        node
        for node in tree.walk()
        if node.kind == _SIMPLE
        and any(_ADDITION.match(word.text) for word in node.assigns)
    ]


def _makers(tree: Outline, additions: list[Node]) -> set[str]:
    """Name the functions that add to CLEANUP_PATHS, directly or not.

    Args:
        tree: The parsed script.
        additions: The statements that add to it.

    Returns:
        The names.
    """
    names = {_function_of(node) for node in additions} - {None}
    edges = [
        (_function_of(node), effective_command(node)[0])
        for node in calls(tree)
        if _function_of(node) is not None
    ]
    grown = True
    while grown:
        grown = False
        for caller, callee in edges:
            if callee in names and caller not in names:
                names.add(caller)
                grown = True
    return names


def misplaced_additions(tree: Outline) -> list[Finding]:
    """Find additions that the main shell never sees.

    Args:
        tree: The parsed script.

    Returns:
        The findings.
    """
    additions = _additions(tree)
    found = [
        Finding(
            node.line,
            node.col,
            "`CLEANUP_PATHS` is added to in a subshell, a command "
            "substitution, a pipeline or a background job, so the path is "
            "lost when that shell ends",
        )
        for node in additions
        if _function_of(node) is None and _in_other_shell(node)
    ]
    makers = _makers(tree, additions)
    found += [
        Finding(
            node.line,
            node.col,
            f"`{effective_command(node)[0]}` adds to CLEANUP_PATHS, so it is "
            "not run in a subshell, a command substitution, a pipeline or a "
            "background job",
        )
        for node in calls(tree)
        if effective_command(node)[0] in makers and _in_other_shell(node)
    ]
    return found


def _is_declaration(node: Node) -> bool:
    """Say whether a statement is `declare -a CLEANUP_PATHS=()`.

    Args:
        node: The statement.

    Returns:
        True if it is.
    """
    words = [word.text for word in node.words_]
    return words[:1] == ["declare"] and words[-1:] == [_DECLARATION]


def _unset_finding(node: Node) -> list[Finding]:
    """Find an `unset` of CLEANUP_PATHS in a statement.

    Args:
        node: The statement.

    Returns:
        The findings.
    """
    words = [literal(word) or "" for word in node.words_]
    if words[:1] != ["unset"]:
        return []
    if not any(text.startswith("CLEANUP_PATHS") for text in words[1:]):
        return []
    return [
        Finding(node.line, node.col, "`unset` drops paths from CLEANUP_PATHS")
    ]


def _assignment_findings(node: Node) -> list[Finding]:
    """Find assignments to CLEANUP_PATHS in a statement.

    Args:
        node: The statement.

    Returns:
        The findings.
    """
    return [
        Finding(
            word.line,
            word.col,
            "CLEANUP_PATHS is only added to with `+=`, never assigned",
        )
        for word in assignment_words(node)
        if _OVERWRITE.match(word.text)
    ]


def tampering(tree: Outline) -> list[Finding]:
    """Find what removes a path from CLEANUP_PATHS before the trap.

    That is an `unset` of it, or an assignment to it other than the
    declaration `declare -a CLEANUP_PATHS=()`.

    Args:
        tree: The parsed script.

    Returns:
        The findings.
    """
    found = []
    for node in tree.walk():
        if node.kind == _SIMPLE and not _is_declaration(node):
            found += _unset_finding(node) + _assignment_findings(node)
    return found
