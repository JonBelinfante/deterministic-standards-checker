# python-kind: library
"""OBS: observability (OBS-001 to OBS-007)."""
from __future__ import annotations

__all__ = [
    "CANONICAL_FUNCTIONS",
    "LEVELS",
    "Obs001",
    "Obs002",
    "Obs003",
    "Obs004",
    "Obs005",
    "Obs006",
    "Obs007",
    "Obs008",
]

from bashcheck.blocks import canonical_lines, code_lines, functions, matches
from bashcheck.commands import calls, command_name, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.libraries import imports_runtime
from bashcheck.outline import Outline
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    after_locals,
    assigned_name,
    assignment_words,
    enclosing_function,
    expansions,
    function_body,
    param_name,
    words_of,
)
from bashcheck.tables import secret_like
from bashcheck.writes import writes
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule

CANONICAL_FUNCTIONS = (
    "log",
    "die",
    "on_error",
    "require_commands",
    "require_integer",
    "start_run_log",
    "end_run_log",
    "cleanup",
    "on_signal",
    "trap_signals",
)
LEVELS = ("INFO", "WARN", "ERROR")


def _command(node, name):
    return (
        node is not None
        and node.kind == "simple"
        and not node.assigns
        and bool(node.words_)
        and literal(node.words_[0]) == name
    )


def _first_statement(fn):
    """The first statement of a function after its `local` lines, or None."""
    statements = after_locals(function_body(fn))
    return statements[0] if statements else None


def _assignments(node, message: str) -> list:
    """Each assignment of RUN_LOG in one node, as a finding with the message; a write already seen is not repeated."""
    findings, seen = [], set()
    for word in assignment_words(node):
        if assigned_name(word) == "RUN_LOG":
            seen.add((word.line, word.col))
            findings.append(Finding(word.line, word.col, message))
    for write in writes(node):
        if write.name == "RUN_LOG" and (write.line, write.col) not in seen:
            findings.append(Finding(write.line, write.col, message))
    return findings


def _start_findings(main) -> list[Finding]:
    target = _first_statement(main)
    if not (
        _command(target, "start_run_log")
        and [w.text for w in target.words_[1:]] == ['"$@"']
    ):
        where = target or main
        return [
            Finding(
                where.line,
                where.col,
                '`main` does not call `start_run_log "$@"` first',
            )
        ]
    return []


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
        if starter is not None and not matches(
            source, starter, "start_run_log"
        ):
            findings.append(
                Finding(
                    starter.line,
                    starter.col,
                    "`start_run_log` is not the canonical text",
                )
            )
        if main is not None:
            findings += _start_findings(main)
        return Outcome(True, findings)


def _declaration(tree):
    return next(
        (
            node
            for node in tree.script.body
            if any(
                assigned_name(w) == "RUN_LOG" for w in assignment_words(node)
            )
        ),
        None,
    )


def _declaration_findings(declaration) -> list[Finding]:
    if declaration is None:
        return [Finding(1, 1, "RUN_LOG is not declared at the top level")]
    if (
        words_of(declaration) != ["declare", "RUN_LOG=''"]
        or declaration.assigns
    ):
        return [
            Finding(
                declaration.line,
                declaration.col,
                "RUN_LOG is not declared as `declare RUN_LOG=''`",
            )
        ]
    return []


def _imported(tree) -> Outcome:
    """A script that imports `runtime.sh` neither declares nor assigns `RUN_LOG`: that file owns it."""
    findings = []
    for node in tree.walk():
        findings += _assignments(
            node, "RUN_LOG belongs to runtime.sh; do not declare or assign it"
        )
    return Outcome(True, findings)


class Obs002(Rule):
    """`RUN_LOG` is declared at the top as `declare RUN_LOG=''` and assigned only inside `start_run_log`."""

    id = "BSH-OBS-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """`RUN_LOG` is declared once at the top level as `declare
        RUN_LOG=''` and assigned only inside `start_run_log`."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        if imports_runtime(tree):
            return _imported(tree)
        declaration = _declaration(tree)
        findings = _declaration_findings(declaration)
        for node in tree.walk():
            if (
                node is declaration
                or enclosing_function(node) == "start_run_log"
            ):
                continue
            findings += _assignments(
                node, "RUN_LOG is assigned outside `start_run_log`"
            )
        return Outcome(True, findings)


def _call_findings(node) -> tuple:
    """(whether the call is a logging call, its findings): `log` with a literal level and one message, no `logger`."""
    if command_name(node) == "log":
        level = literal(node.words_[1]) if len(node.words_) > 1 else None
        bad = len(node.words_) != 3 or level not in LEVELS
        return True, (
            [
                Finding(
                    node.line,
                    node.col,
                    "`log` takes a literal level (INFO, WARN or "
                    "ERROR) and one message",
                )
            ]
            if bad
            else []
        )
    if effective_command(node)[0] == "logger":
        return True, [Finding(node.line, node.col, "`logger` bypasses `log`")]
    return False, []


def _run_log_writes(node) -> list[Finding]:
    """A redirection into RUN_LOG anywhere but inside `log`."""
    if enclosing_function(node) == "log":
        return []
    return [
        Finding(
            redirect.line,
            redirect.col,
            "writes to RUN_LOG directly instead of through `log`",
        )
        for redirect in node.redirs
        if redirect.target is not None
        and any(
            param_name(p) == "RUN_LOG" for p in expansions(redirect.target)
        )
    ]


class Obs003(TreeRule):
    """All logging goes through `log LEVEL MESSAGE`, with a literal level."""

    id = "BSH-OBS-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Every `log` call takes a literal level (INFO, WARN or ERROR) and
        one message; `logger` is not used; and nothing writes to
        `RUN_LOG` except `log` itself."""
        outcome = Outcome()
        for node in calls(tree):
            applies, found = _call_findings(node)
            direct = _run_log_writes(node)
            outcome.applicable = outcome.applicable or applies or bool(direct)
            outcome.findings += found + direct
        return outcome


def _trap_findings(source: SourceFile, tree) -> list[Finding]:
    """The first trap (outside `trap_signals`) is the canonical ERR trap."""
    traps = sorted(
        (
            n
            for n in calls(tree)
            if effective_command(n)[0] == "trap"
            and enclosing_function(n) != "trap_signals"
        ),
        key=lambda n: (n.line, n.col),
    )
    if not traps:
        return [Finding(1, 1, "there is no ERR trap")]
    if code_lines(source, traps[0].line, traps[0].end_line) != canonical_lines(
        "trap-err"
    ):
        return [
            Finding(
                traps[0].line,
                traps[0].col,
                "the first trap is not the canonical ERR trap",
            )
        ]
    return []


class Obs004(Rule):
    """The first trap is the canonical ERR trap, and `on_error` is the canonical function."""

    id = "BSH-OBS-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-OBS-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = _trap_findings(source, tree)
        handler = functions(source).get("on_error")
        if handler is not None and not matches(source, handler, "on_error"):
            findings.append(
                Finding(
                    handler.line,
                    handler.col,
                    "`on_error` is not the canonical text",
                )
            )
        return Outcome(True, findings)


def _end_findings(cleanup) -> list[Finding]:
    first = _first_statement(cleanup)
    if not (
        _command(first, "end_run_log")
        and [w.text for w in first.words_[1:]] == ['"${status}"']
    ):
        where = first or cleanup
        return [
            Finding(
                where.line,
                where.col,
                '`cleanup` does not first call `end_run_log "${status}"`',
            )
        ]
    return []


class Obs005(Rule):
    """`cleanup`, the EXIT handler, ends the run through `end_run_log`, which is the canonical function."""

    id = "BSH-OBS-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The first statement of `cleanup` after its `local` lines is
        `end_run_log "${status}"`, and a function named `end_run_log` in
        the file is the canonical text."""
        fns = functions(source)
        cleanup, ender = fns.get("cleanup"), fns.get("end_run_log")
        if cleanup is None and ender is None:
            return Outcome()
        findings = []
        if ender is not None and not matches(source, ender, "end_run_log"):
            findings.append(
                Finding(
                    ender.line,
                    ender.col,
                    "`end_run_log` is not the canonical text",
                )
            )
        if cleanup is not None:
            findings += _end_findings(cleanup)
        return Outcome(True, findings)


def _is_work_function(name: str, called: set) -> bool:
    """Called by `main`, and not `main`, `usage`, a canonical function, or a `require_*` or `check_*`."""
    return not (
        name == "main"
        or name not in called
        or name == "usage"
        or name in CANONICAL_FUNCTIONS
        or name.startswith(("require_", "check_"))
    )


def _logs_info(first) -> bool:
    """`log INFO "literal message"`."""
    return (
        _command(first, "log")
        and len(first.words_) == 3
        and literal(first.words_[1]) == "INFO"
        and first.words_[2].static_value() is not None
    )


class Obs006(Rule):
    """Each work function that `main` calls logs an INFO line when it starts (definition 16)."""

    id = "BSH-OBS-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """In a large script, each work function that `main` calls (not
        `usage`, the canonical functions, or `require_*` and `check_*`)
        logs a literal INFO line as its first statement after its
        `local` lines.
        """
        fns = functions(source)
        main = fns.get("main")
        if main is None:
            return Outcome()
        called = {command_name(node) for node in calls(main)}
        outcome = Outcome()
        for name, fn in fns.items():
            if not _is_work_function(name, called):
                continue
            outcome.applicable = True
            first = _first_statement(fn)
            if not _logs_info(first):
                where = first or fn
                outcome.findings.append(
                    Finding(
                        where.line,
                        where.col,
                        f"`{name}` does not log an INFO line when it starts",
                    )
                )
        return outcome


class Obs007(TreeRule):
    """Log messages never expand a secret-like variable."""

    id = "BSH-OBS-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-OBS-007.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) not in ("log", "die"):
                continue
            outcome.applicable = True
            for word in node.words_[1:]:
                for part in expansions(word):
                    name = param_name(part)
                    if name and secret_like(name):
                        outcome.findings.append(
                            Finding(
                                part.line,
                                part.col,
                                f"`{name}` looks like a secret and "
                                "is written to the log",
                            )
                        )
        return outcome


def _entry(body):
    """The index of the last top-level `main "$@"`, or None."""
    return next(
        (
            index
            for index in range(len(body) - 1, -1, -1)
            if words_of(body[index]) == ["main", '"$@"']
        ),
        None,
    )


def _indexes(body, wanted) -> list[int]:
    """The indexes of the top-level simple commands that `wanted` accepts."""
    return [
        index
        for index, node in enumerate(body)
        if node.kind == "simple" and wanted(node)
    ]


def _canonical_findings(source: SourceFile) -> list[Finding]:
    findings = []
    for name in ("on_signal", "trap_signals"):
        node = functions(source).get(name)
        if node is not None and not matches(source, node, name):
            findings.append(
                Finding(
                    node.line, node.col, f"`{name}` is not the canonical text"
                )
            )
    return findings


def _missing_call(body, entry) -> Finding:
    """Reported at `main "$@"`, or at line 1 when there is none."""
    where = body[entry] if entry is not None else None
    return Finding(
        where.line if where else 1,
        where.col if where else 1,
        'there is no `trap_signals` call before `main "$@"`',
    )


def _misplaced(body, calls_at: list, entry) -> list[Finding]:
    """A `trap_signals` call before the last top-level `trap`, or after `main "$@"`."""
    traps = _indexes(body, lambda n: effective_command(n)[0] == "trap")
    return [
        Finding(
            body[i].line,
            body[i].col,
            '`trap_signals` goes after the two traps and before `main "$@"`',
        )
        for i in calls_at
        if (traps and i < max(traps)) or (entry is not None and i > entry)
    ]


class Obs008(Rule):
    """A script calls `trap_signals` after its two traps and before `main "$@"`, so a signal ends the log neatly."""

    id = "BSH-OBS-008"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The top-level statement `trap_signals` (no arguments) comes
        after the last `trap` command and before `main "$@"`. A missing
        call is reported at `main "$@"`, or at line 1 when there is
        none. `on_signal` and `trap_signals`, when the file defines
        them, are the canonical text."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = _canonical_findings(source)
        body = tree.script.body
        entry = _entry(body)
        calls_at = _indexes(body, lambda n: words_of(n) == ["trap_signals"])
        if not calls_at:
            findings.append(_missing_call(body, entry))
        return Outcome(True, findings + _misplaced(body, calls_at, entry))
