# python-kind: library
"""ARR: declarations, commands and IFS (ARR-003 to ARR-006)."""
from __future__ import annotations

__all__ = ["Arr003", "Arr004", "Arr005", "Arr006"]

import re

from bashcheck.commands import (
    calls,
    command_name,
    command_word,
    is_lookup,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.libraries import RUNTIME_STATE, imports_runtime
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.arr_shared import (
    DECLARERS,
    _MAPFILE,
    _PARAM,
    _READARRAY,
    _READONLY,
    _SIMPLE,
    array_words,
    declared_as_array,
    mapfile_target,
)
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_function,
    iter_parts,
)


def _collect(
    tree: Outline,
) -> tuple[
    dict[str, list[tuple[int, int, set[str]]]],
    list[tuple[Node, str, int, int]],
]:
    """Where arrays are declared, by scope, and where used or filled.

    Args:
        tree: The parsed script.

    Returns:
        The declarations by scope, and the uses.
    """
    declared: dict[str, list[tuple[int, int, set[str]]]] = {}
    uses: list[tuple[Node, str, int, int]] = []
    for node in tree.walk():
        if node.kind != _SIMPLE:
            continue
        scope = enclosing_function(node) or ""
        names = declared_as_array(node)
        if names:
            declared.setdefault(scope, []).extend(
                [(node.line, node.col, {name}) for name in names]
            )
        uses += _uses_in(node)
    return declared, uses


def _uses_in(node: Node) -> list[tuple[Node, str, int, int]]:
    uses = []
    if command_name(node) not in DECLARERS or not declared_as_array(node):
        uses += [
            (node, assigned_name(word), word.line, word.col)
            for word in array_words(node)
        ]
    if command_name(node) in (_MAPFILE, _READARRAY):
        target = mapfile_target(node)
        if target is not None:
            uses.append((node, literal(target), target.line, target.col))
    return uses


def _undeclared(
    uses: list[tuple[Node, str, int, int]],
    declared: dict[str, list[tuple[int, int, set[str]]]],
    supplied: set[str],
) -> list[Finding]:
    found = []
    for node, name, line, col in uses:
        if name in supplied:
            continue
        if not _declared_before(
            declared, enclosing_function(node) or "", name, (line, col)
        ):
            found.append(
                Finding(
                    line,
                    col,
                    f"`{name}` is an array but is not declared "
                    "with `-a` or `-A`",
                )
            )
    return found


def _declared_before(
    declared: dict[str, list[tuple[int, int, set[str]]]],
    scope: str,
    name: str,
    at: tuple[int, int],
) -> bool:
    """Whether a name is declared as an array before a place.

    Whether `name` is declared as an array earlier, in its own function
    or at the top level.

    Args:
        declared: The array declarations, by scope.
        scope: The function holding the use, or empty.
        name: The array's name.
        at: The place of the use.

    Returns:
        True when its function or the top level declares it earlier.
    """

    for key in {scope, ""}:
        earlier = (
            name in declaration[2] and (declaration[0], declaration[1]) < at
            for declaration in declared.get(key, [])
        )
        if any(earlier):
            return True
    return False


class Arr003(TreeRule):
    """Arrays are declared explicitly.

    Arrays are declared explicitly: `local -a`, `declare -a`, or `-A`.
    """

    rule_id = "BSH-ARR-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-003.

        Collect where arrays are declared (by scope) and where each is
        used or filled, then report a use with no earlier declaration in
        its own function or at the top level.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        declared, uses = _collect(tree)
        supplied = (
            set(RUNTIME_STATE) if imports_runtime(tree) else set()
        )  # declared in runtime.sh
        return Outcome(
            bool(uses) or bool(declared), _undeclared(uses, declared, supplied)
        )


def _finding(node: Node) -> Finding | None:
    command = command_name(node)
    if enclosing_function(node) is not None:
        if command in ("declare", "typeset", _READONLY, "export"):
            return Finding(
                node.line,
                node.col,
                f"an array inside a function is `local -a`, not `{command}`",
            )
        return None
    names = declared_as_array(node) or {
        assigned_name(word) for word in array_words(node)
    }
    return _top_level_finding(node, command, names)


def _top_level_finding(
    node: Node, command: str, names: set[str]
) -> Finding | None:
    """A top-level array is `readonly -a`; CLEANUP_PATHS is exempt.

    Args:
        node: The statement.
        command: The declaration command.
        names: The arrays the statement declares.

    Returns:
        The finding, or None.
    """
    names = {name for name in names if name != "CLEANUP_PATHS"}
    if names and not (command == _READONLY and declared_as_array(node)):
        return Finding(
            node.line,
            node.col,
            "a top-level array is a constant: `readonly -a NAME=(...)`",
        )
    return None


class Arr004(TreeRule):
    """A temporary array is `local`, a top-level one `readonly -a`.

    A temporary array is `local` inside a function; a top-level array is
    `readonly -a` (except CLEANUP_PATHS).
    """

    rule_id = "BSH-ARR-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-004.

        Inside a function an array is `local -a`, so `declare`,
        `typeset`, `readonly` and `export` are reported. At the top
        level it is a constant: `readonly -a NAME=(...)`.
        `CLEANUP_PATHS` is exempt.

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
            if not (array_words(node) or declared_as_array(node)):
                continue
            outcome.applicable = True
            finding = _finding(node)
            if finding is not None:
                outcome.findings.append(finding)
        return outcome


class Arr005(TreeRule):
    """A command held in a variable is an array, run quoted.

    A command held in a variable is an array run as `"${cmd[@]}"`; no
    other expansion is in command position.
    """

    rule_id = "BSH-ARR-005"
    ARRAY_FORM = re.compile(r'^"\$\{[A-Za-z_][A-Za-z0-9_]*\[@\]\}"$')

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            word = command_word(node)
            if word is None or is_lookup(node):
                continue
            outcome.applicable = True
            if any(
                part.kind == _PARAM for part in iter_parts(word.parts)
            ) and not self.ARRAY_FORM.match(word.text):
                outcome.findings.append(
                    Finding(
                        word.line,
                        word.col,
                        f"`{word.text}` is run as a command; hold "
                        "the command in an array and run "
                        f'`"${{cmd[@]}}"`',
                    )
                )
        return outcome


class Arr006(TreeRule):
    """`IFS` is assigned only as a prefix to a single `read`."""

    rule_id = "BSH-ARR-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-006.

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
            for word in assignment_words(node):
                if assigned_name(word) != "IFS":
                    continue
                outcome.applicable = True
                prefix_of_read = (
                    word in node.assigns and command_name(node) == "read"
                )
                if not prefix_of_read:
                    outcome.findings.append(
                        Finding(
                            word.line,
                            word.col,
                            "`IFS` is changed for the rest of the "
                            "script; assign it only as a prefix "
                            "to `read`",
                        )
                    )
        return outcome
