# python-kind: library
"""OBS: traps, work functions and log messages (OBS-004 to OBS-008)."""
from __future__ import annotations

__all__ = [
    "CANONICAL_FUNCTIONS",
    "Obs004",
    "Obs005",
    "Obs006",
    "Obs007",
    "Obs008",
]

from bashcheck.blocks import canonical_lines, code_lines, functions, matches
from bashcheck.commands import calls, command_name, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.obs_shared import (
    _LOG,
    _LOG_WORDS,
    _MAIN,
    _START_RUN_LOG,
    _command,
    _first_statement,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    enclosing_function,
    expansions,
    param_name,
    words_of,
)
from bashcheck.tables import secret_like


_ON_ERROR = "on_error"

_END_RUN_LOG = "end_run_log"

_TRAP_SIGNALS = "trap_signals"

CANONICAL_FUNCTIONS = (
    _LOG,
    "die",
    _ON_ERROR,
    "require_commands",
    "require_integer",
    _START_RUN_LOG,
    _END_RUN_LOG,
    "cleanup",
    "on_signal",
    _TRAP_SIGNALS,
)


def _trap_findings(source: SourceFile, tree) -> list[Finding]:
    """The first trap outside `trap_signals` is the ERR trap.

    Args:
        source: The file being judged.
        tree: The parsed file.

    Returns:
        The findings.
    """
    traps = sorted(
        (
            node
            for node in calls(tree)
            if effective_command(node)[0] == "trap"
            and enclosing_function(node) != _TRAP_SIGNALS
        ),
        key=lambda node: (node.line, node.col),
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
    """The ERR trap comes first, and `on_error` is canonical."""

    rule_id = "BSH-OBS-004"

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
        handler = functions(source).get(_ON_ERROR)
        if handler is not None and not matches(source, handler, _ON_ERROR):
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
        _command(first, _END_RUN_LOG)
        and [word.text for word in first.words_[1:]] == ['"${status}"']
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
    """`cleanup` ends the run through the canonical `end_run_log`.

    `cleanup` is the EXIT handler.
    """

    rule_id = "BSH-OBS-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge `cleanup` and `end_run_log`.

        The first statement of `cleanup` after its `local` lines is
        `end_run_log "${status}"`, and a function named `end_run_log` in
        the file is the canonical text.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        fns = functions(source)
        cleanup, ender = fns.get("cleanup"), fns.get(_END_RUN_LOG)
        if cleanup is None and ender is None:
            return Outcome()
        findings = []
        if ender is not None and not matches(source, ender, _END_RUN_LOG):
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


def _is_work_function(name: str, called: set[str]) -> bool:
    """Whether a function does the work of the script.

    Args:
        name: The command name.
        called: The functions that `main` calls.

    Returns:
        True if `main` calls it and it is not `main`, `usage`, a
        canonical function, or a `require_*` or `check_*`.
    """
    return not (
        name == _MAIN
        or name not in called
        or name == "usage"
        or name in CANONICAL_FUNCTIONS
        or name.startswith(("require_", "check_"))
    )


def _logs_info(first) -> bool:
    """Whether a statement is `log INFO "literal message"`.

    Args:
        first: The statement.

    Returns:
        True if it is.
    """
    return (
        _command(first, _LOG)
        and len(first.words_) == _LOG_WORDS
        and literal(first.words_[1]) == "INFO"
        and first.words_[2].static_value() is not None
    )


class Obs006(Rule):
    """Each work function of `main` logs an INFO line at its start.

    See definition 16.
    """

    rule_id = "BSH-OBS-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the first statement of each work function.

        In a large script, each work function that `main` calls (not
        `usage`, the canonical functions, or `require_*` and `check_*`)
        logs a literal INFO line as its first statement after its
        `local` lines.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        fns = functions(source)
        main = fns.get(_MAIN)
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


def _logged_secrets(node: Node) -> list[Finding]:
    """Each secret-like variable given to a logging call.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    found = []
    for word in node.words_[1:]:
        found += [
            Finding(
                part.line,
                part.col,
                f"`{param_name(part)}` looks like a secret and "
                "is written to the log",
            )
            for part in expansions(word)
            if param_name(part) and secret_like(param_name(part))
        ]
    return found


class Obs007(TreeRule):
    """Log messages never expand a secret-like variable."""

    rule_id = "BSH-OBS-007"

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
            if command_name(node) not in (_LOG, "die"):
                continue
            outcome.applicable = True
            outcome.findings += _logged_secrets(node)
        return outcome


def _entry(body):
    """Find the last top-level `main "$@"`.

    Args:
        body: The top-level statements.

    Returns:
        Its index, or None.
    """
    return next(
        (
            index
            for index in range(len(body) - 1, -1, -1)
            if words_of(body[index]) == [_MAIN, '"$@"']
        ),
        None,
    )


def _indexes(body, wanted) -> list[int]:
    """The indexes of the top-level simple commands that are accepted.

    Args:
        body: The top-level statements.
        wanted: The test of a command.

    Returns:
        The indexes.
    """
    return [
        index
        for index, node in enumerate(body)
        if node.kind == "simple" and wanted(node)
    ]


def _canonical_findings(source: SourceFile) -> list[Finding]:
    findings = []
    for name in ("on_signal", _TRAP_SIGNALS):
        node = functions(source).get(name)
        if node is not None and not matches(source, node, name):
            findings.append(
                Finding(
                    node.line, node.col, f"`{name}` is not the canonical text"
                )
            )
    return findings


def _missing_call(body, entry) -> Finding:
    """Report a missing `trap_signals` call.

    Args:
        body: The top-level statements.
        entry: The index of `main "$@"`, or None.

    Returns:
        A finding at `main "$@"`, or at line 1 when there is none.
    """
    where = body[entry] if entry is not None else None
    return Finding(
        where.line if where else 1,
        where.col if where else 1,
        'there is no `trap_signals` call before `main "$@"`',
    )


def _misplaced(body: list[Node], calls_at: list[int], entry) -> list[Finding]:
    """A `trap_signals` call in the wrong place.

    That is before the last top-level `trap`, or after `main "$@"`.

    Args:
        body: The top-level statements.
        calls_at: The indexes of the calls.
        entry: The index of `main "$@"`, or None.

    Returns:
        The findings.
    """
    traps = _indexes(body, lambda node: effective_command(node)[0] == "trap")
    return [
        Finding(
            body[index].line,
            body[index].col,
            '`trap_signals` goes after the two traps and before `main "$@"`',
        )
        for index in calls_at
        if (traps and index < max(traps))
        or (entry is not None and index > entry)
    ]


class Obs008(Rule):
    """A script calls `trap_signals` between its traps and `main "$@"`.

    So a signal ends the log neatly.
    """

    rule_id = "BSH-OBS-008"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the call to `trap_signals` and the signal functions.

        The top-level statement `trap_signals` (no arguments) comes
        after the last `trap` command and before `main "$@"`. A missing
        call is reported at `main "$@"`, or at line 1 when there is
        none. `on_signal` and `trap_signals`, when the file defines
        them, are the canonical text.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = _canonical_findings(source)
        body = tree.script.body
        entry = _entry(body)
        calls_at = _indexes(
            body, lambda node: words_of(node) == [_TRAP_SIGNALS]
        )
        if not calls_at:
            findings.append(_missing_call(body, entry))
        return Outcome(True, findings + _misplaced(body, calls_at, entry))
