# python-kind: library
"""OBS: observability (OBS-001 to OBS-003)."""
from __future__ import annotations

__all__ = ["LEVELS", "Obs001", "Obs002", "Obs003"]

from bashcheck.blocks import functions, matches
from bashcheck.commands import calls, command_name, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.libraries import imports_runtime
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
    assigned_name,
    assignment_words,
    enclosing_function,
    expansions,
    param_name,
    words_of,
)
from bashcheck.writes import writes


_RUN_LOG = "RUN_LOG"

LEVELS = ("INFO", "WARN", "ERROR")


def _assignments(node: Node, message: str) -> list[Finding]:
    """Each assignment of RUN_LOG in one node, as a finding.

    A write already seen is not repeated.

    Args:
        node: The syntax node.
        message: The finding message.

    Returns:
        The findings.
    """
    findings, seen = [], set()
    for word in assignment_words(node):
        if assigned_name(word) == _RUN_LOG:
            seen.add((word.line, word.col))
            findings.append(Finding(word.line, word.col, message))
    findings += [
        Finding(write.line, write.col, message)
        for write in writes(node)
        if write.name == _RUN_LOG and (write.line, write.col) not in seen
    ]
    return findings


def _start_findings(main) -> list[Finding]:
    target = _first_statement(main)
    if not (
        _command(target, _START_RUN_LOG)
        and [word.text for word in target.words_[1:]] == ['"$@"']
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
    """`main` calls the canonical `start_run_log "$@"` first."""

    rule_id = "BSH-OBS-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge `start_run_log` and the call to it.

        `start_run_log` is the canonical text, and `main` calls it as
        its first statement.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        fns = functions(source)
        main, starter = fns.get(_MAIN), fns.get(_START_RUN_LOG)
        if main is None and starter is None:
            return Outcome()
        findings = []
        if starter is not None and not matches(
            source, starter, _START_RUN_LOG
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
                assigned_name(word) == _RUN_LOG
                for word in assignment_words(node)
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
    """Judge a script that imports `runtime.sh`.

    It neither declares nor assigns `RUN_LOG`: that file owns it.

    Args:
        tree: The parsed file.

    Returns:
        What the rule found.
    """
    findings = []
    for node in tree.walk():
        findings += _assignments(
            node, "RUN_LOG belongs to runtime.sh; do not declare or assign it"
        )
    return Outcome(True, findings)


class Obs002(Rule):
    """`RUN_LOG` is declared at the top and assigned in one function.

    The declaration is `declare RUN_LOG=''`; only `start_run_log`
    assigns it.
    """

    rule_id = "BSH-OBS-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge where `RUN_LOG` is declared and assigned.

        `RUN_LOG` is declared once at the top level as `declare
        RUN_LOG=''` and assigned only inside `start_run_log`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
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
                or enclosing_function(node) == _START_RUN_LOG
            ):
                continue
            findings += _assignments(
                node, "RUN_LOG is assigned outside `start_run_log`"
            )
        return Outcome(True, findings)


def _call_findings(node: Node) -> tuple[bool, list[Finding]]:
    """Judge one command as a logging call.

    `log` takes a literal level and one message, and `logger` is not
    used.

    Args:
        node: The syntax node.

    Returns:
        Whether the call is a logging call, and its findings.
    """
    if command_name(node) == _LOG:
        level = literal(node.words_[1]) if len(node.words_) > 1 else None
        bad = len(node.words_) != _LOG_WORDS or level not in LEVELS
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
    """A redirection into RUN_LOG anywhere but inside `log`.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    if enclosing_function(node) == _LOG:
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
            param_name(part) == _RUN_LOG
            for part in expansions(redirect.target)
        )
    ]


class Obs003(TreeRule):
    """All logging goes through `log LEVEL MESSAGE`, level literal."""

    rule_id = "BSH-OBS-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge every logging call and write to `RUN_LOG`.

        Every `log` call takes a literal level (INFO, WARN or ERROR) and
        one message; `logger` is not used; and nothing writes to
        `RUN_LOG` except `log` itself.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            applies, found = _call_findings(node)
            direct = _run_log_writes(node)
            outcome.applicable = outcome.applicable or applies or bool(direct)
            outcome.findings += found + direct
        return outcome
