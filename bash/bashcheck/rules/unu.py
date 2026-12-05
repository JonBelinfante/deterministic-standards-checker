# python-kind: library
"""UNU: unused code (UNU-001 to UNU-003)."""
from __future__ import annotations

__all__ = ["TERMINATORS", "Unu001", "Unu002", "Unu003"]

import re

from bashcheck.blocks import functions
from bashcheck.calls import call_graph, trap_handlers
from bashcheck.commands import command_name
from bashcheck.config import Thresholds
from bashcheck.header import header_of
from bashcheck.libraries import RUNTIME_STATE, imports_runtime
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import iter_parts, param_name
from bashcheck.writes import writes

TERMINATORS = ("return", "exit", "break", "continue")


_WORDS = re.compile(
    r"[A-Za-z_][A-Za-z0-9_]*"
)  # anything that looks like a variable name


def _first_writes(tree: Outline):
    """Find the first write of each variable worth checking.

    A prefix assignment (`X=1 cmd`) and an export are not checked, nor
    are `_` and `IFS`.

    Args:
        tree: The parsed file.

    Returns:
        Those writes, and the names that are exported.
    """
    first: dict[str, object] = {}
    exported: set[str] = set()
    for node in tree.walk():
        for write in writes(node):
            if write.how == "export":
                exported.add(write.name)
            if (
                write.how in ("prefix", "export")
                or write.name == "_"
                or write.name == "IFS"
            ):
                continue
            first.setdefault(write.name, write)
    return first, exported


_SUBSCRIPT = re.compile(r"\[([^\]]*)\]")


def _param_names(part: Part) -> set[str]:
    """The names read in an expansion and in its subscript.

    Args:
        part: The expansion.

    Returns:
        The names.
    """
    name = param_name(part)
    if not name:
        return set()
    inner = _SUBSCRIPT.findall(part.text)
    return {name}.union(*map(_WORDS.findall, inner))


def _part_names(tree: Outline) -> set[str]:
    """The names read in an expansion and in `$(( ))`.

    Args:
        tree: The parsed file.

    Returns:
        The names.
    """
    read: set[str] = set()
    for part, _ in tree.parts():
        if part.kind == "param":
            read |= _param_names(part)
        elif part.kind == "arith":
            read.update(
                _WORDS.findall(
                    "".join(
                        piece.text for piece in iter_parts(part.inner or [])
                    )
                )
            )
    return read


def _tested_with_v(node) -> set[str]:
    """The names tested with `-v` in a `[[ ]]` test.

    Args:
        node: The syntax node.

    Returns:
        The names.
    """
    words = [getattr(item, "text", "") for item in node.items]
    return {
        words[item + 1].strip("\"'")
        for item, text in enumerate(words)
        if text == "-v" and item + 1 < len(words)
    }


class Unu001(TreeRule):
    """Every variable assigned or declared is also read in the file."""

    rule_id = "BSH-UNU-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-UNU-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        first, exported = _first_writes(tree)
        if not first:
            return Outcome()
        read = self._names_read(tree)
        outcome = Outcome(True)
        supplied = (
            set(RUNTIME_STATE) if imports_runtime(tree) else set()
        )  # runtime.sh reads them
        outcome.findings = [
            Finding(write.line, write.col, f"`{name}` is set but never read")
            for name, write in first.items()
            if name not in read
            and name not in exported
            and name not in supplied
        ]
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome

    @classmethod
    def _names_read(cls, tree: Outline) -> set[str]:
        """Every name the file reads.

        It may be read in an expansion, in arithmetic, or as the operand
        of `[[ -v name ]]`.

        Args:
            tree: The parsed file.

        Returns:
            The names.
        """
        return _part_names(tree) | cls._node_names(tree)

    @classmethod
    def _node_names(cls, tree: Outline) -> set[str]:
        """The names read in `(( ))`, `for` headers and `[[ -v ]]`.

        The `for` header is the C-style one.

        Args:
            tree: The parsed file.

        Returns:
            The names.
        """
        read: set[str] = set()
        for node in tree.walk():
            if node.kind == "arith":
                read.update(_WORDS.findall(node.text))
            elif node.kind == "for" and node.arith:
                read.update(_WORDS.findall(node.arith))
            elif node.kind == "test":
                read.update(_tested_with_v(node))
        return read


def _called(tree: Outline) -> set[str]:
    """The functions called by another function, or named by a `trap`.

    Args:
        tree: The parsed file.

    Returns:
        The names.
    """
    called: set[str] = set(trap_handlers(tree))
    for owner, names in call_graph(tree).items():
        called |= {name for name in names if name != owner}
    return called


class Unu002(Rule):
    """Every function is called at least once, or is named by a `trap`.

    Libraries are exempt.
    """

    rule_id = "BSH-UNU-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-UNU-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        fns = functions(source)
        if not fns:
            return Outcome()
        called = _called(tree)
        findings = [
            Finding(fn.line, fn.col, f"`{name}` is never called")
            for name, fn in fns.items()
            if name not in called
        ]
        return Outcome(True, findings)


def _after_terminators(statements: list[Node]) -> tuple[bool, list[Finding]]:
    """Find the statements that follow a terminator.

    Args:
        statements: The statements in order.

    Returns:
        Whether the list has a terminator, and a finding for each
        statement after one.
    """
    ends = [
        index
        for index, stmt in enumerate(statements)
        if stmt.kind == "simple"
        and not stmt.assigns
        and command_name(stmt) in TERMINATORS
    ]
    return bool(ends), [
        Finding(
            statements[index + 1].line,
            statements[index + 1].col,
            "this can never run: it follows "
            f"`{command_name(statements[index])}`",
        )
        for index in ends
        if index + 1 < len(statements)
    ]


class Unu003(TreeRule):
    """No command directly follows an unconditional exit from its block.

    That is after `return`, `exit`, `break` or `continue`.
    """

    rule_id = "BSH-UNU-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-UNU-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            for statements in node.body_lists():
                if node.kind in ("pipeline", "andor"):
                    continue
                applies, found = _after_terminators(statements)
                outcome.applicable = outcome.applicable or applies
                outcome.findings += found
        return outcome
