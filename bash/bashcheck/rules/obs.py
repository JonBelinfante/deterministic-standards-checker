"""OBS: observability (OBS-001 to OBS-007)."""
from __future__ import annotations

from ..blocks import canonical_lines, code_lines, functions, matches
from ..commands import calls, command_name, effective_command, literal
from ..config import Thresholds
from ..libraries import imports_runtime
from ..outline import Outline
from ..sources import SourceFile
from ..statements import (after_locals, assigned_name, assignment_words, enclosing_function, expansions,
                          function_body, param_name, words_of, writes)
from ..tables import secret_like
from .base import Finding, Outcome, Rule, TreeRule

CANONICAL_FUNCTIONS = ("log", "die", "on_error", "require_commands", "require_integer", "start_run_log", "end_run_log",
                       "cleanup", "on_signal", "trap_signals")
LEVELS = ("INFO", "WARN", "ERROR")


def _command(node, name):
    return node is not None and node.kind == "simple" and not node.assigns and bool(node.words_) \
        and literal(node.words_[0]) == name


class Obs001(Rule):
    """`main` calls `start_run_log "$@"` first, and it is the canonical function."""

    id = "BSH-OBS-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """`start_run_log` is the canonical text, and `main` calls it as its first statement."""
        fns = functions(source)
        main, starter = fns.get("main"), fns.get("start_run_log")
        if main is None and starter is None:
            return Outcome()
        findings = []
        if starter is not None and not matches(source, starter, "start_run_log"):
            findings.append(Finding(starter.line, starter.col, "`start_run_log` is not the canonical text"))
        if main is not None:
            statements = after_locals(function_body(main))
            target = statements[0] if statements else None
            if not (_command(target, "start_run_log") and [w.text for w in target.words_[1:]] == ['"$@"']):
                where = target or main
                findings.append(Finding(where.line, where.col, '`main` does not call `start_run_log "$@"` first'))
        return Outcome(True, findings)


class Obs002(Rule):
    """`RUN_LOG` is declared at the top as `declare RUN_LOG=''` and assigned only inside `start_run_log`."""

    id = "BSH-OBS-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """`RUN_LOG` is declared once at the top level as `declare RUN_LOG=''` and assigned only inside
        `start_run_log`."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        if imports_runtime(tree):
            return self._imported(tree)
        declaration = next((n for n in tree.script.body
                            if any(assigned_name(w) == "RUN_LOG" for w in assignment_words(n))), None)
        if declaration is None:
            findings.append(Finding(1, 1, "RUN_LOG is not declared at the top level"))
        elif words_of(declaration) != ["declare", "RUN_LOG=''"] or declaration.assigns:
            findings.append(Finding(declaration.line, declaration.col, "RUN_LOG is not declared as `declare RUN_LOG=''`"))
        for node in tree.walk():
            if node is declaration or enclosing_function(node) == "start_run_log":
                continue
            seen = set()
            for word in assignment_words(node):
                if assigned_name(word) == "RUN_LOG":
                    seen.add((word.line, word.col))
                    findings.append(Finding(word.line, word.col, "RUN_LOG is assigned outside `start_run_log`"))
            for write in writes(node):
                if write.name == "RUN_LOG" and (write.line, write.col) not in seen:
                    findings.append(Finding(write.line, write.col, "RUN_LOG is assigned outside `start_run_log`"))
        return Outcome(True, findings)


    @staticmethod
    def _imported(tree) -> Outcome:
        """A script that imports `runtime.sh` neither declares nor assigns `RUN_LOG`: that file owns it."""
        findings = []
        for node in tree.walk():
            seen = set()
            for word in assignment_words(node):
                if assigned_name(word) == "RUN_LOG":
                    seen.add((word.line, word.col))
                    findings.append(Finding(word.line, word.col, "RUN_LOG belongs to runtime.sh; do not declare or assign it"))
            for write in writes(node):
                if write.name == "RUN_LOG" and (write.line, write.col) not in seen:
                    findings.append(Finding(write.line, write.col, "RUN_LOG belongs to runtime.sh; do not declare or assign it"))
        return Outcome(True, findings)


class Obs003(TreeRule):
    """All logging goes through `log LEVEL MESSAGE`, with a literal level."""

    id = "BSH-OBS-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Every `log` call takes a literal level (INFO, WARN or ERROR) and one message; `logger` is not used; and
        nothing writes to `RUN_LOG` except `log` itself."""
        outcome = Outcome()
        for node in calls(tree):
            name = command_name(node)
            if name == "log":
                outcome.applicable = True
                level = literal(node.words_[1]) if len(node.words_) > 1 else None
                if len(node.words_) != 3 or level not in LEVELS:
                    outcome.findings.append(Finding(node.line, node.col,
                                                    "`log` takes a literal level (INFO, WARN or ERROR) and one message"))
            elif effective_command(node)[0] == "logger":
                outcome.applicable = True
                outcome.findings.append(Finding(node.line, node.col, "`logger` bypasses `log`"))
            if enclosing_function(node) != "log":
                for r in node.redirs:
                    if r.target is not None and any(param_name(p) == "RUN_LOG" for p in expansions(r.target)):
                        outcome.applicable = True
                        outcome.findings.append(Finding(r.line, r.col, "writes to RUN_LOG directly instead of through `log`"))
        return outcome


class Obs004(Rule):
    """The first trap is the canonical ERR trap, and `on_error` is the canonical function."""

    id = "BSH-OBS-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        traps = sorted((n for n in calls(tree) if effective_command(n)[0] == "trap" and enclosing_function(n) != "trap_signals"),
                       key=lambda n: (n.line, n.col))
        if not traps:
            findings.append(Finding(1, 1, "there is no ERR trap"))
        elif code_lines(source, traps[0].line, traps[0].end_line) != canonical_lines("trap-err"):
            findings.append(Finding(traps[0].line, traps[0].col, "the first trap is not the canonical ERR trap"))
        handler = functions(source).get("on_error")
        if handler is not None and not matches(source, handler, "on_error"):
            findings.append(Finding(handler.line, handler.col, "`on_error` is not the canonical text"))
        return Outcome(True, findings)


class Obs005(Rule):
    """`cleanup`, the EXIT handler, ends the run through `end_run_log`, which is the canonical function."""

    id = "BSH-OBS-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The first statement of `cleanup` after its `local` lines is `end_run_log "${status}"`, and a function named
        `end_run_log` in the file is the canonical text."""
        fns = functions(source)
        cleanup, ender = fns.get("cleanup"), fns.get("end_run_log")
        if cleanup is None and ender is None:
            return Outcome()
        findings = []
        if ender is not None and not matches(source, ender, "end_run_log"):
            findings.append(Finding(ender.line, ender.col, "`end_run_log` is not the canonical text"))
        if cleanup is not None:
            statements = after_locals(function_body(cleanup))
            first = statements[0] if statements else None
            ok = _command(first, "end_run_log") and [w.text for w in first.words_[1:]] == ['"${status}"']
            if not ok:
                where = first or cleanup
                findings.append(Finding(where.line, where.col, '`cleanup` does not first call `end_run_log "${status}"`'))
        return Outcome(True, findings)


class Obs006(Rule):
    """Each work function that `main` calls logs an INFO line when it starts (definition 16)."""

    id = "BSH-OBS-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """In a large script, each work function that `main` calls (not `usage`, the canonical functions, or
        `require_*` and `check_*`) logs a literal INFO line as its first statement after its `local` lines."""
        fns = functions(source)
        main = fns.get("main")
        if main is None:
            return Outcome()
        called = {command_name(n) for n in calls(main)}
        outcome = Outcome()
        for name, fn in fns.items():
            if name == "main" or name not in called or name == "usage" or name in CANONICAL_FUNCTIONS \
                    or name.startswith(("require_", "check_")):
                continue
            outcome.applicable = True
            statements = after_locals(function_body(fn))
            first = statements[0] if statements else None
            ok = (_command(first, "log") and len(first.words_) == 3 and literal(first.words_[1]) == "INFO"
                  and first.words_[2].static_value() is not None)
            if not ok:
                where = first or fn
                outcome.findings.append(Finding(where.line, where.col, f"`{name}` does not log an INFO line when it starts"))
        return outcome


class Obs007(TreeRule):
    """Log messages never expand a secret-like variable."""

    id = "BSH-OBS-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) not in ("log", "die"):
                continue
            outcome.applicable = True
            for word in node.words_[1:]:
                for part in expansions(word):
                    name = param_name(part)
                    if name and secret_like(name):
                        outcome.findings.append(Finding(part.line, part.col, f"`{name}` looks like a secret and is written to the log"))
        return outcome


class Obs008(Rule):
    """A script calls `trap_signals` after its two traps and before `main "$@"`, so a signal ends the log neatly."""

    id = "BSH-OBS-008"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The top-level statement `trap_signals` (no arguments) comes after the last `trap` command and before
        `main "$@"`. A missing call is reported at `main "$@"`, or at line 1 when there is none. `on_signal` and
        `trap_signals`, when the file defines them, are the canonical text."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        for name in ("on_signal", "trap_signals"):
            node = functions(source).get(name)
            if node is not None and not matches(source, node, name):
                findings.append(Finding(node.line, node.col, f"`{name}` is not the canonical text"))
        body = tree.script.body
        entry = next((i for i in range(len(body) - 1, -1, -1) if words_of(body[i]) == ["main", '"$@"']), None)
        traps = [i for i, n in enumerate(body) if n.kind == "simple" and effective_command(n)[0] == "trap"]
        calls_at = [i for i, n in enumerate(body) if n.kind == "simple" and words_of(n) == ["trap_signals"]]
        if not calls_at:
            where = body[entry] if entry is not None else None
            findings.append(Finding(where.line if where else 1, where.col if where else 1,
                                    "there is no `trap_signals` call before `main \"$@\"`"))
        for i in calls_at:
            if (traps and i < max(traps)) or (entry is not None and i > entry):
                findings.append(Finding(body[i].line, body[i].col,
                                        "`trap_signals` goes after the two traps and before `main \"$@\"`"))
        return Outcome(True, findings)
