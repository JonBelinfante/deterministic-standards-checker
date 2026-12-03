"""SUB: subshells, background jobs, traps, exec (SUB-001 to SUB-005)."""
from __future__ import annotations


from ..blocks import code_lines, canonical_lines, functions
from ..commands import calls, command_chain, command_name, effective_command, literal
from ..config import Thresholds
from ..outline import Node, Outline
from ..sources import SourceFile
from ..statements import (assigned_name, enclosing_function, enclosing_simple, function_body, next_statement, 
                          words_of)
from .base import Finding, Outcome, Rule, TreeRule


def _inside_substitution(node: Node) -> bool:
    return enclosing_simple(node) is not None


def _in_subshell(node: Node) -> bool:
    p = node.parent
    while p is not None:
        if p.kind == "subshell":
            return True
        if p.kind == "simple":
            return False  # a command substitution starts a new context
        p = p.parent
    return False


class Sub001(TreeRule):
    """`cd` appears only inside a subshell or a command substitution. No `pushd` or `popd`."""

    id = "BSH-SUB-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            name = effective_command(node)[0]
            if name in ("pushd", "popd"):
                outcome.applicable = True
                outcome.findings.append(Finding(node.line, node.col, f"`{name}` is not allowed; use `( cd dir && ... )`"))
            elif name == "cd":
                outcome.applicable = True
                if not _in_subshell(node) and not _inside_substitution(node):
                    outcome.findings.append(Finding(node.line, node.col, "`cd` changes the directory for the rest of the script; do it inside `( ... )`"))
        return outcome


class Sub002(TreeRule):
    """Subshells do not nest (definition 5)."""

    id = "BSH-SUB-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "subshell":
                outcome.applicable = True
                if _in_subshell(node):
                    outcome.findings.append(Finding(node.line, node.col, "a subshell inside a subshell"))
        return outcome


class Sub003(TreeRule):
    """A background job is followed by `pid=$!` into a `local`, and the same function waits for it (definition 15)."""

    id = "BSH-SUB-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "simple":
                name = command_name(node)
                if name in ("disown", "nohup", "coproc"):
                    outcome.applicable = True
                    outcome.findings.append(Finding(node.line, node.col, f"`{name}` is not allowed"))
                if name == "wait" and len(node.words_) == 1:
                    outcome.applicable = True
                    outcome.findings.append(Finding(node.line, node.col, "a bare `wait` waits for everything; wait for the job's pid"))
            if node.background:
                outcome.applicable = True
                self._job(source, node, outcome)
        return outcome

    @staticmethod
    def _pid_word(follower):
        """The `pid=$!` assignment that follows a background job, or None."""
        if follower is not None and follower.kind == "simple" and len(follower.assigns) == 1 \
                and not follower.words_ and follower.assigns[0].text.endswith("=$!"):
            return follower.assigns[0]
        return None

    def _job(self, source: SourceFile, job: Node, outcome: Outcome) -> None:
        follower = next_statement(job)
        word = self._pid_word(follower)
        if word is None:
            outcome.findings.append(Finding(job.line, job.col, "a background job must be followed by `pid=$!`"))
            return
        name = assigned_name(word)
        scope = self._scope(job)
        if not self._declared_local(scope, follower, name):
            outcome.findings.append(Finding(word.line, word.col, f"`{name}` is not declared `local` before the job starts"))
        if not self._waited_for(scope, name):
            outcome.findings.append(Finding(job.line, job.col, f"the function never uses the status of `wait \"${{{name}}}\"`"))

    @staticmethod
    def _scope(node: Node) -> Node:
        p = node.parent
        while p is not None and p.kind not in ("function", "script"):
            p = p.parent
        return p

    @staticmethod
    def _declared_local(scope: Node, before: Node, name: str) -> bool:
        for n in scope.walk(into_substitutions=False):
            if n.kind == "simple" and words_of(n)[:1] == ["local"] and (n.line, n.col) < (before.line, before.col):
                if any((literal(w) or w.text).split("=", 1)[0] == name for w in n.words_[1:]):
                    return True
        return False

    @staticmethod
    def _waited_for(scope: Node, name: str) -> bool:
        """Whether `scope` waits for the background job whose process ID is in `name`, by `wait "${name}"` as a
        condition or on the left of `||` or `&&`."""
        target = f'"${{{name}}}"'
        return any(Sub003._node_waits(n, target) for n in scope.walk(into_substitutions=False))

    @staticmethod
    def _is_wait(n: Node, target: str) -> bool:
        while n.kind == "pipeline" and len(n.stages) == 1:
            n = n.stages[0]
        return n.kind == "simple" and words_of(n)[:2] == ["wait", target]

    @staticmethod
    def _node_waits(n: Node, target: str) -> bool:
        """A condition of an `if`, `while` or `until` that is the `wait`, or a `wait` on the left of `||` or `&&`."""
        if n.kind in ("if", "while", "until"):
            conds = [b.cond for b in n.branches] if n.kind == "if" else [n.cond]
            return any(Sub003._is_wait(c, target) for cond in conds for c in cond)
        return n.kind == "andor" and any(Sub003._is_wait(item, target) for item in n.items[:-1])


class Sub004(Rule):
    """The only traps are the two canonical lines, after the functions and before `main "$@"`."""

    id = "BSH-SUB-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Only the two canonical traps are used (ERR and EXIT), both after the functions and before `main "$@"`,
        and the EXIT trap is present."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        body = tree.script.body
        last_function, entry = self._bounds(body)
        canonical = (canonical_lines("trap-err"), canonical_lines("trap-exit"))
        findings, has_exit = self._trap_findings(source, tree, body, (last_function, entry), canonical)
        if not has_exit:
            findings.append(Finding(1, 1, "there is no `trap cleanup EXIT`"))
        return Outcome(True, findings)

    @staticmethod
    def _bounds(body: list) -> tuple:
        """(the index of the last function, the index of `main "$@"` or the end): the traps go between them."""
        last_function = max((i for i, n in enumerate(body) if n.kind == "function"), default=-1)
        entry = next((i for i in range(len(body) - 1, -1, -1) if words_of(body[i]) == ["main", '"$@"']), len(body))
        return last_function, entry

    def _trap_findings(self, source: SourceFile, tree, body: list, bounds: tuple, canonical: tuple) -> tuple:
        """(findings, whether the EXIT trap is among them) for every trap outside `trap_signals`, in order."""
        findings = []
        has_exit = False
        traps = (n for n in calls(tree) if effective_command(n)[0] == "trap" and enclosing_function(n) != "trap_signals")
        for node in sorted(traps, key=lambda n: (n.line, n.col)):
            text = code_lines(source, node.line, node.end_line)
            if text not in canonical:
                findings.append(Finding(node.line, node.col, "this trap is not one of the two canonical traps"))
                continue
            has_exit = has_exit or text == canonical[1]
            if not self._placed(body, node, bounds):
                findings.append(Finding(node.line, node.col, "the traps go after the functions and before `main \"$@\"`"))
        return findings, has_exit

    @staticmethod
    def _placed(body: list, node, bounds: tuple) -> bool:
        index = next((i for i, n in enumerate(body) if n is node), None)
        return index is not None and bounds[0] < index < bounds[1]


class Sub005(TreeRule):
    """`exec` appears only as the last command of `main`."""

    id = "BSH-SUB-005"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        main = functions(source).get("main")
        last = function_body(main)[-1] if main is not None and function_body(main) else None
        outcome = Outcome()
        for node in calls(tree):
            if "exec" not in command_chain(node):
                continue
            outcome.applicable = True
            if node is not last:
                outcome.findings.append(Finding(node.line, node.col, "`exec` replaces the shell; it is only for the last command of `main`"))
        return outcome
