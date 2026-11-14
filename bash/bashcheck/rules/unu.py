"""UNU: unused code (UNU-001 to UNU-003)."""
from __future__ import annotations

import re

from ..blocks import functions
from ..calls import call_graph, trap_handlers
from ..commands import command_name
from ..config import Thresholds
from ..libraries import RUNTIME_STATE, imports_runtime
from ..header import header_of
from ..outline import Outline
from ..sources import SourceFile
from ..statements import iter_parts, param_name, writes
from .base import Finding, Outcome, Rule, TreeRule

TERMINATORS = ("return", "exit", "break", "continue")


_WORDS = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")  # anything that looks like a variable name


class Unu001(TreeRule):
    """Every variable that is assigned or declared is also read somewhere in the file."""

    id = "BSH-UNU-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        first, exported = self._first_writes(tree)
        if not first:
            return Outcome()
        read = self._names_read(tree)
        outcome = Outcome(True)
        supplied = set(RUNTIME_STATE) if imports_runtime(tree) else set()  # runtime.sh reads them
        for name, w in first.items():
            if name not in read and name not in exported and name not in supplied:
                outcome.findings.append(Finding(w.line, w.col, f"`{name}` is set but never read"))
        outcome.findings.sort(key=lambda f: (f.line, f.column))
        return outcome

    @staticmethod
    def _first_writes(tree: Outline):
        """(the first write of each variable worth checking, the names that are exported).

        A prefix assignment (`X=1 cmd`) and an export are not checked, nor are `_` and `IFS`."""
        first: dict[str, object] = {}
        exported: set[str] = set()
        for node in tree.walk():
            for w in writes(node):
                if w.how == "export":
                    exported.add(w.name)
                if w.how in ("prefix", "export") or w.name == "_" or w.name == "IFS":
                    continue
                first.setdefault(w.name, w)
        return first, exported

    @classmethod
    def _names_read(cls, tree: Outline) -> set[str]:
        """Every name the file reads: in an expansion, in arithmetic, or as the operand of `[[ -v name ]]`."""
        read: set[str] = set()
        for part, _ in tree.parts():
            if part.kind == "param":
                name = param_name(part)
                if name:
                    read.add(name)
                    for inner in re.findall(r"\[([^\]]*)\]", part.text):
                        read.update(_WORDS.findall(inner))
            elif part.kind == "arith":
                read.update(_WORDS.findall("".join(p.text for p in iter_parts(part.inner or []))))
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
        """The names tested with `-v` in a `[[ ]]` test."""
        words = [getattr(i, "text", "") for i in node.items]
        return {words[i + 1].strip("\"'") for i, t in enumerate(words) if t == "-v" and i + 1 < len(words)}


class Unu002(Rule):
    """Every function is called at least once, or is named by a `trap`. Libraries are exempt."""

    id = "BSH-UNU-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        fns = functions(source)
        if not fns:
            return Outcome()
        graph = call_graph(tree)
        called: set[str] = set(trap_handlers(tree))
        for owner, names in graph.items():
            called |= {n for n in names if n != owner}
        outcome = Outcome(True)
        for name, fn in fns.items():
            if name not in called:
                outcome.findings.append(Finding(fn.line, fn.col, f"`{name}` is never called"))
        return outcome


class Unu003(TreeRule):
    """No command directly after an unconditional `return`, `exit`, `break` or `continue` in the same block."""

    id = "BSH-UNU-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            for statements in node.body_lists():
                if node.kind in ("pipeline", "andor"):
                    continue
                for i, stmt in enumerate(statements):
                    if stmt.kind == "simple" and not stmt.assigns and command_name(stmt) in TERMINATORS:
                        outcome.applicable = True
                        if i + 1 < len(statements):
                            follower = statements[i + 1]
                            outcome.findings.append(Finding(follower.line, follower.col,
                                                            f"this can never run: it follows `{command_name(stmt)}`"))
        return outcome
