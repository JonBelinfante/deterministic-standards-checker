# python-kind: library
"""ARR: arrays (ARR-001 and ARR-002)."""
from __future__ import annotations

__all__ = ["Arr001", "Arr002", "GLOB", "SUBSCRIPTED", "array_names"]

import re

from bashcheck.commands import command_name, literal
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.arr_shared import (
    _DASH,
    _MAPFILE,
    _PARAM,
    _READARRAY,
    _SIMPLE,
    array_words,
    declared_as_array,
    mapfile_target,
)
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    expansions,
    iter_parts,
    param_name,
)


_SUBSCRIPT_GROUP = 4

_INDEX_PREFIX = re.compile(r"^\[[^\]]*\]\+?=")

GLOB = re.compile(r"[*?\[]")

SUBSCRIPTED = re.compile(
    r"""
    ^\$
    (\{[\#!]?)?                  # the opening brace, with `#` or `!`
    ([A-Za-z_][A-Za-z0-9_]*)     # the name
    (\[([^\]]*)\])?              # the subscript, in brackets and without
    """,
    re.VERBOSE,
)


def array_names(tree: Outline) -> set[str]:
    """Every name the file treats as an array.

    Args:
        tree: The parsed script.

    Returns:
        The names.
    """
    names: set[str] = set()
    for node in tree.walk():
        if node.kind != _SIMPLE:
            continue
        names |= declared_as_array(node)
        names |= {assigned_name(word) for word in array_words(node)}
        names |= _filled_names(node)
    return {name for name in names if name}


def _filled_names(node: Node) -> set[str]:
    """The arrays a `mapfile`, `readarray` or `read -a` call fills.

    Args:
        node: The statement.

    Returns:
        The names.
    """
    name = command_name(node)
    if name in (_MAPFILE, _READARRAY):
        target = mapfile_target(node)
        return {literal(target)} if target is not None else set()
    if name == "read":
        return _read_array_targets(node)
    return set()


def _read_array_targets(node: Node) -> set[str]:
    args = node.words_[1:]
    return {
        literal(args[index + 1]) or ""
        for index, word in enumerate(args)
        if literal(word)
        and literal(word).startswith(_DASH)
        and "a" in literal(word)[1:]
        and index + 1 < len(args)
    }


class _Text:
    """A literal part with an element's `[index]=` taken off.

    Attributes:
        kind: The kind of the part.
        text: Its text.
    """

    def __init__(self, kind: str, text: str) -> None:
        self.kind, self.text = kind, text


def _without_subscript(part):
    match = _INDEX_PREFIX.match(part.text)
    return _Text(part.kind, part.text[match.end() :]) if match else part


def _element_findings(word: Word) -> list[Finding]:
    found = []
    for part in word.parts:
        if part.kind != "array":
            continue
        for element in part.inner:
            why = _unsafe(element)
            if why:
                found.append(Finding(element.line, element.col, why))
    return found


def _unsafe(element: Word) -> str | None:
    for index, part in enumerate(element.parts):
        judged = part
        if index == 0 and part.kind == "lit":
            judged = _without_subscript(part)
        if judged.kind in (_PARAM, "cmdsub", "backtick", "arith", "procsub"):
            return (
                "an array element with an unquoted expansion splits "
                "into several elements; quote it"
            )
        if judged.kind == "lit" and GLOB.search(judged.text):
            return (
                "an array element with an unquoted pattern is "
                "expanded by the shell; quote it"
            )
    return None


def _mapfile(node: Node, outcome: Outcome) -> None:
    """Check one `mapfile` call.

    Check one `mapfile` call: it needs `-t`, it must not read a command
    substitution directly, and when it reads a variable it should run
    only if that variable is tested non-empty.

    Args:
        node: The call.
        outcome: The outcome being built, changed in place.
    """
    if not _has_t(node):
        outcome.findings.append(
            Finding(node.line, node.col, "`mapfile` needs `-t`")
        )
    for redirect in node.redirs:
        why = _herestring_problem(node, redirect)
        if why:
            outcome.findings.append(Finding(node.line, node.col, why))


def _has_t(node: Node) -> bool:
    options = [
        literal(word) or ""
        for word in node.words_[1:]
        if (literal(word) or "").startswith(_DASH)
    ]
    return any(
        option.startswith(_DASH)
        and not option.startswith("--")
        and "t" in option[1:]
        for option in options
    )


def _herestring_problem(node: Node, redirect) -> str | None:
    """What is wrong with a `<<<` that feeds `mapfile`.

    What is wrong with a `<<<` that feeds `mapfile`: a command
    substitution, or a variable not tested non-empty.

    Args:
        node: The `mapfile` call.
        redirect: The here-string redirection.

    Returns:
        The problem, or None.
    """
    if redirect.op != "<<<" or redirect.target is None:
        return None
    if any(
        name.kind in ("cmdsub", "backtick")
        for name in iter_parts(redirect.target.parts)
    ):
        return "capture the output first, then `mapfile` it"
    names = [param_name(name) for name in expansions(redirect.target)]
    if names and not _guarded_by_nonempty_test(node, names):
        return (
            "`mapfile` should run only when the captured output is not empty"
        )
    return None


def _guarded_by_nonempty_test(node: Node, names: list[str]) -> bool:
    """Whether an enclosing `if` tests one of the variables with `-n`.

    Args:
        node: The statement.
        names: The variables, any one of which may be tested.

    Returns:
        True when such an `if` encloses the statement.
    """
    parent = node.parent
    while parent is not None:
        if parent.kind == "if" and any(
            _tests_nonempty(branch, names) for branch in parent.branches
        ):
            return True
        parent = parent.parent
    return False


def _tests_nonempty(branch, names: list[str]) -> bool:
    items = []
    for node in branch.cond:
        items += getattr(node, "items", [])
    text = " ".join(getattr(item, "text", "") for item in items)
    return "-n" in text and any(name and name in text for name in names)


class Arr001(TreeRule):
    """Array elements are literals or quoted; `mapfile` is guarded.

    Array elements are literals or double-quoted expansions; `mapfile`
    has `-t` and a captured, non-empty source.
    """

    rule_id = "BSH-ARR-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            for word in array_words(node):
                outcome.applicable = True
                outcome.findings += _element_findings(word)
            if command_name(node) in (_MAPFILE, _READARRAY):
                outcome.applicable = True
                _mapfile(node, outcome)
        return outcome


def _why(part, names: set[str], *, quoted: bool) -> str | None:
    if part.kind != _PARAM:
        return None
    match = SUBSCRIPTED.match(part.text)
    if not match or match.group(2) not in names:
        return None
    return _problem(
        (match.group(1) or "{")[1:],
        match.group(2),
        match.group(_SUBSCRIPT_GROUP),
        part.text,
        quoted=quoted,
    )


def _problem(
    prefix: str, name: str, subscript: str | None, text: str, *, quoted: bool
) -> str | None:
    """What is wrong with one expansion of an array, by its subscript.

    What is wrong with one expansion of an array, by its subscript; an
    indexed element is fine.

    Args:
        prefix: The `#` or `!` before the name, if any.
        name: The array's name.
        subscript: The subscript of the expansion.
        text: The text of the expansion.
        quoted: Whether the expansion is quoted.

    Returns:
        The problem, or None; an indexed element is fine.
    """
    if subscript is None:  # `${!name}` is an indirect reference, not the array
        return (
            None
            if prefix == "!"
            else f"`{text}` gives only the first element of `{name}`"
        )
    if subscript == "*":
        return (
            None
            if prefix == "#"
            else f"`{text}` joins the elements of `{name}`; use "
            f'`"${{{name}[@]}}"`'
        )
    if subscript == "@":
        return (
            None
            if prefix in ("#", "!") or quoted
            else f"`{text}` must be in double quotes"
        )
    return None


class Arr002(TreeRule):
    """Arrays are expanded only as `"${name[@]}"`."""

    rule_id = "BSH-ARR-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-002.

        Report each array expansion that is not `"${name[@]}"`: a bare
        name (the first element only), `[*]` (joins the elements) or an
        unquoted `[@]`. Indexed elements and the `#` and `!` forms are
        fine.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        names = array_names(tree)
        if not names:
            return Outcome()
        outcome = Outcome(True)
        for part, quoted in tree.parts():
            why = _why(part, names, quoted=quoted)
            if why is not None:
                outcome.findings.append(Finding(part.line, part.col, why))
        return outcome
