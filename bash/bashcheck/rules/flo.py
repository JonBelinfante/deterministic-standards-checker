"""FLO: control flow (FLO-001 to FLO-010)."""
from __future__ import annotations

import re
from typing import Optional

from ..blocks import functions
from ..calls import trap_handlers
from ..commands import calls, command_name, literal
from ..config import Thresholds
from ..libraries import is_runtime_path
from ..outline import Node, Outline
from ..sources import SourceFile
from ..statements import function_body, iter_parts, words_of
from .base import Finding, Outcome, Rule, TreeRule

VARIABLE = re.compile(r'^"?\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?"?$')
ARITH_COMPARISON = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*==\s*[0-9]+\s*$")
GLOB = re.compile(r"[*?\[]")


def _ifs(tree) -> list[Node]:
    return [n for n in tree.walk() if n.kind == "if"]


def _is_colon(node: Node) -> bool:
    return node.kind == "simple" and not node.assigns and not node.redirs and words_of(node) == [":"]


class Flo001(TreeRule):
    """An `if` has at most `max_elif_branches` `elif` branches."""

    id = "BSH-FLO-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in _ifs(tree):
            outcome.applicable = True
            elifs = [b for b in node.branches if b.kw == "elif"]
            if len(elifs) > config.max_elif_branches:
                extra = elifs[config.max_elif_branches]
                outcome.findings.append(Finding(extra.line, extra.col,
                                                f"{len(elifs)} `elif` branches; the limit is {config.max_elif_branches}"))
        return outcome


class Flo002(TreeRule):
    """An `if`/`elif` chain on one variable against literals is a `case` (definition 3)."""

    id = "BSH-FLO-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) < 2:
                continue
            outcome.applicable = True
            names = {self._variable(b.cond) for b in node.branches}
            if len(names) == 1 and None not in names:
                outcome.findings.append(Finding(node.line, node.col, f"every branch compares `{names.pop()}` with a literal; use `case`"))
        return outcome

    def _variable(self, cond: list[Node]) -> Optional[str]:
        """The one variable a condition compares with literals, or None."""
        if len(cond) != 1:
            return None
        node = cond[0]
        if node.kind == "andor":
            return self._alternatives(node)
        if node.kind == "arith":
            m = ARITH_COMPARISON.match(node.text)
            return m.group(1) if m else None
        return self._test_variable(node) if node.kind == "test" else None

    def _alternatives(self, node: Node) -> Optional[str]:
        """`a == 1 || a == 2`: the one variable every alternative compares."""
        if any(op != "||" for op in node.ops):
            return None
        names = {self._variable([item]) for item in node.items}
        return names.pop() if len(names) == 1 else None

    @staticmethod
    def _test_variable(node: Node) -> Optional[str]:
        """`[[ $x == literal ]]` or `[ $x = literal ]`: the variable, when the literal has no glob character."""
        items = [getattr(i, "text", None) for i in node.items]
        words = node.items
        if Flo002._compares_to_a_literal(items, words):
            m = VARIABLE.match(items[0] or "")
            literal_value = words[2].static_value()
            if m and literal_value is not None and not GLOB.search(literal_value):
                return m.group(1)
        return None

    @staticmethod
    def _compares_to_a_literal(items: list, words: list) -> bool:
        return len(items) == 3 and items[1] in ("==", "=") and hasattr(words[2], "static_value")


class Flo003(TreeRule):
    """An `if` with any `elif` ends with an explicit `else`."""

    id = "BSH-FLO-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) > 1:
                outcome.applicable = True
                if node.else_body is None:
                    outcome.findings.append(Finding(node.line, node.col, "an `if` with `elif` has no `else`"))
        return outcome


class Flo004(TreeRule):
    """Every `case` has a `*)` branch."""

    id = "BSH-FLO-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = True
                if not any(p.text == "*" for b in node.branches for p in b.patterns):
                    outcome.findings.append(Finding(node.line, node.col, "this `case` has no `*)` branch"))
        return outcome


class Flo005(TreeRule):
    """No empty branch, and no branch containing only `:` (definition 4)."""

    id = "BSH-FLO-005"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Report a branch, loop body or group that is only `:`, and a `case` branch that is empty or only `:`.
        Applicable to a file that has any of these constructs."""
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = outcome.applicable or bool(node.branches)
                outcome.findings += self._case_findings(node)
            for body in self._bodies(node):
                outcome.applicable = True
                if len(body) == 1 and _is_colon(body[0]):
                    outcome.findings.append(Finding(body[0].line, body[0].col, "this branch is only `:`; invert the condition"))
        return outcome

    @staticmethod
    def _bodies(node: Node) -> list[list[Node]]:
        """The statement lists of an `if`, a loop or a group; a `case` is judged branch by branch."""
        if node.kind == "if":
            return [b.body for b in node.branches] + ([node.else_body] if node.else_body is not None else [])
        if node.kind in ("while", "until", "for", "select", "group"):
            return [node.body]
        return []

    @staticmethod
    def _case_findings(node: Node) -> list[Finding]:
        found = []
        for branch in node.branches:
            if not branch.body:
                found.append(Finding(branch.line, branch.col, "this `case` branch does nothing"))
            elif len(branch.body) == 1 and _is_colon(branch.body[0]):
                found.append(Finding(branch.body[0].line, branch.body[0].col, "this `case` branch is only `:`"))
        return found


class Flo006(TreeRule):
    """`$?` is not tested."""

    id = "BSH-FLO-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Report each test of `$?`, except inside the first statement of a function that a `trap` names as its
        handler."""
        handlers = trap_handlers(tree)
        if is_runtime_path(source.path):
            handlers = handlers | {"on_error", "cleanup"}  # the traps are in the importing script
        exempt = set()
        for name, fn in functions(source).items():
            if name in handlers:
                exempt.update(id(n) for n in function_body(fn)[0].walk())
        outcome = Outcome()
        for node in tree.walk():
            if id(node) in exempt:
                continue
            for p in self._status_parts(node):
                outcome.applicable = True
                outcome.findings.append(Finding(p.line, p.col, "`$?` is tested; use `if cmd; then` or `cmd || handler`"))
        return outcome

    @staticmethod
    def _status_parts(node: Node) -> list:
        return [p for word in node.words() for p in iter_parts(word.parts) if p.kind == "param" and p.text in ("$?", "${?}")]


class Flo007(TreeRule):
    """A loop that reads lines uses `while IFS= read -r line` (one variable)."""

    id = "BSH-FLO-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """A `while` loop that reads lines is `while IFS= read -r name`: empty `IFS`, the single option `-r` and
        one variable."""
        outcome = Outcome()
        for loop in tree.walk():
            if loop.kind != "while":
                continue
            for cond in loop.cond:
                if cond.kind != "simple" or command_name(cond) != "read":
                    continue
                outcome.applicable = True
                if not self._canonical_read(cond):
                    outcome.findings.append(Finding(cond.line, cond.col, "a line-reading loop is `while IFS= read -r line`"))
        return outcome

    @staticmethod
    def _canonical_read(cond: Node) -> bool:
        """`IFS= read -r name`: an empty `IFS`, the one option `-r`, and one variable."""
        return Flo007._empty_ifs(cond) and Flo007._options(cond) == ["-r"] and len(Flo007._names(cond)) == 1

    @staticmethod
    def _options(cond: Node) -> list:
        return [literal(w) for w in cond.words_[1:] if (literal(w) or "").startswith("-")]

    @staticmethod
    def _names(cond: Node) -> list:
        return [w for w in cond.words_[1:] if not (literal(w) or "-").startswith("-")]

    @staticmethod
    def _empty_ifs(cond: Node) -> bool:
        return any(a.text in ("IFS=", "IFS=''", 'IFS=""') for a in cond.assigns)


class Flo008(TreeRule):
    """`while true`, `while :` and `until false` must contain a `break`, `return` or `exit`."""

    id = "BSH-FLO-008"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for loop in tree.walk():
            if not self._is_endless(loop):
                continue
            outcome.applicable = True
            if not self._leaves(loop.body):
                outcome.findings.append(Finding(loop.line, loop.col, "this loop never ends: it has no `break`, `return` or `exit`"))
        return outcome

    @staticmethod
    def _is_endless(loop: Node) -> bool:
        """`while true`, `while :` or `until false`."""
        if loop.kind not in ("while", "until") or len(loop.cond) != 1 or loop.cond[0].kind != "simple":
            return False
        words = words_of(loop.cond[0])
        return (loop.kind == "while" and words in (["true"], [":"])) or (loop.kind == "until" and words == ["false"])

    @staticmethod
    def _exits(node: Node, nested: bool) -> bool:
        """`return` or `exit`, or a `break` that is not inside a loop nested in the body."""
        if node.kind != "simple":
            return False
        name = command_name(node)
        return name in ("return", "exit") or (name == "break" and not nested)

    def _leaves(self, body: list[Node], nested: bool = False) -> bool:
        for node in body:
            if self._exits(node, nested):
                return True
            if node.kind == "function":
                continue
            inside = nested or node.kind in ("while", "until", "for", "select")
            for lst in node.body_lists():
                if self._leaves(lst, inside):
                    return True
        return False


class Flo009(TreeRule):
    """`break` and `continue` take no numeric argument."""

    id = "BSH-FLO-009"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) in ("break", "continue"):
                outcome.applicable = True
                if len(node.words_) > 1:
                    arg = node.words_[1]
                    outcome.findings.append(Finding(arg.line, arg.col, f"`{node.words_[0].text}` takes no argument"))
        return outcome


class Flo010(TreeRule):
    """A `for` loop over a glob needs `shopt -s nullglob` set earlier (a risky rule)."""

    id = "BSH-FLO-010"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """A `for` loop over a glob needs `shopt -s nullglob` earlier in the file. The latest earlier `shopt` that
        sets or unsets `nullglob` decides."""
        changes = sorted((n.line, n.col, state) for n in calls(tree) if command_name(n) == "shopt"
                         for state in self._nullglob_states(words_of(n)))
        outcome = Outcome()
        for loop in tree.walk():
            for word in self._glob_words(loop):
                outcome.applicable = True
                if not self._nullglob_on(changes, loop):
                    outcome.findings.append(Finding(word.line, word.col, "a glob needs `shopt -s nullglob` earlier in the script"))
        return outcome

    @staticmethod
    def _glob_words(loop: Node) -> list:
        """The words a `for` loop runs over that hold a glob character."""
        if loop.kind != "for" or not loop.items:
            return []
        return [w for w in loop.items if any(p.kind == "lit" and GLOB.search(p.text) for p in w.parts)]

    @staticmethod
    def _nullglob_on(changes: list, loop: Node) -> bool:
        """The latest `shopt` before the loop sets nullglob."""
        earlier = [on for line, col, on in changes if (line, col) < (loop.line, loop.col)]
        return bool(earlier and earlier[-1])

    @staticmethod
    def _nullglob_states(words: list[str]) -> list[bool]:
        """For one `shopt` command: True each time it sets nullglob (`-s`), False each time it unsets it (`-u`)."""
        states, mode = [], None
        for w in words:
            if w == "-s":
                mode = True
            elif w == "-u":
                mode = False
            elif w == "nullglob" and mode is not None:
                states.append(mode)
        return states

