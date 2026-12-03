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
from bashcheck.outline import Node, Outline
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
        for w in writes(node):
            if w.how == "export":
                exported.add(w.name)
            if (
                w.how in ("prefix", "export")
                or w.name == "_"
                or w.name == "IFS"
            ):
                continue
            first.setdefault(w.name, w)
    return first, exported


class Unu001(TreeRule):
    """Every variable assigned or declared is also read in the file."""

    id = "BSH-UNU-001"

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
        for name, w in first.items():
            if (
                name not in read
                and name not in exported
                and name not in supplied
            ):
                outcome.findings.append(
                    Finding(w.line, w.col, f"`{name}` is set but never read")
                )
        outcome.findings.sort(key=lambda f: (f.line, f.column))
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
        return cls._part_names(tree) | cls._node_names(tree)

    @staticmethod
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
                name = param_name(part)
                if name:
                    read.add(name)
                    for inner in re.findall(r"\[([^\]]*)\]", part.text):
                        read.update(_WORDS.findall(inner))
            elif part.kind == "arith":
                read.update(
                    _WORDS.findall(
                        "".join(p.text for p in iter_parts(part.inner or []))
                    )
                )
        return read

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
                read.update(cls._tested_with_v(node))
        return read

    @staticmethod
    def _tested_with_v(node) -> set[str]:
        """The names tested with `-v` in a `[[ ]]` test.

        Args:
            node: The syntax node.

        Returns:
            The names.
        """
        words = [getattr(i, "text", "") for i in node.items]
        return {
            words[i + 1].strip("\"'")
            for i, t in enumerate(words)
            if t == "-v" and i + 1 < len(words)
        }


def _called(tree: Outline) -> set[str]:
    """The functions called by another function, or named by a `trap`.

    Args:
        tree: The parsed file.

    Returns:
        The names.
    """
    called: set[str] = set(trap_handlers(tree))
    for owner, names in call_graph(tree).items():
        called |= {n for n in names if n != owner}
    return called


class Unu002(Rule):
    """Every function is called at least once, or is named by a `trap`.

    Libraries are exempt.
    """

    id = "BSH-UNU-002"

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
        outcome = Outcome(True)
        for name, fn in fns.items():
            if name not in called:
                outcome.findings.append(
                    Finding(fn.line, fn.col, f"`{name}` is never called")
                )
        return outcome


def _after_terminators(statements: list[Node]) -> tuple[bool, list[Finding]]:
    """Find the statements that follow a terminator.

    Args:
        statements: The statements in order.

    Returns:
        Whether the list has a terminator, and a finding for each
        statement after one.
    """
    ends = [
        i
        for i, stmt in enumerate(statements)
        if stmt.kind == "simple"
        and not stmt.assigns
        and command_name(stmt) in TERMINATORS
    ]
    return bool(ends), [
        Finding(
            statements[i + 1].line,
            statements[i + 1].col,
            f"this can never run: it follows `{command_name(statements[i])}`",
        )
        for i in ends
        if i + 1 < len(statements)
    ]


class Unu003(TreeRule):
    """No command directly follows an unconditional exit from its block.

    That is after `return`, `exit`, `break` or `continue`.
    """

    id = "BSH-UNU-003"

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
