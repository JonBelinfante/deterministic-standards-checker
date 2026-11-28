"""TIR: script tiers (TIR-001 to TIR-004).

The tier itself is worked out in bashcheck/tier.py. These rules check that a script carries the template its tier
needs.
"""
from __future__ import annotations

from ..blocks import functions, matches
from ..config import Thresholds
from ..sources import SourceFile
from ..statements import words_of
from ..tier import medium_triggers, missing_functions, own_code_lines, tier_of
from .base import Finding, Outcome, Rule

SMALL_MAIN_MESSAGE = '"unknown option: ${1} (try --help)"'
SMALL_RUN_LOG = ["readonly", 'RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"']


class Tir001(Rule):
    """A script whose own code is too long for the small tier carries the template of the tier its size gives it."""

    id = "BSH-TIR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tier = tier_of(source, config.max_small_lines, config.max_medium_lines)
        if tier is None:
            return Outcome()
        lines = own_code_lines(source)
        by_size = "large" if lines > config.max_medium_lines else "medium" if lines > config.max_small_lines else "small"
        if by_size == "small":
            return Outcome()
        missing = missing_functions(source, by_size)
        if missing:
            return Outcome(True, [Finding(1, 1, f"{lines} lines of own code make this a {by_size} script, which also needs "
                                                + ", ".join(f"`{m}`" for m in missing))])
        return Outcome(True)


class Tir002(Rule):
    """A script that uses `mktemp`, a `trap`, or an option that takes a value carries the medium template."""

    id = "BSH-TIR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tier = tier_of(source, config.max_small_lines, config.max_medium_lines)
        if tier is None:
            return Outcome()
        triggers = medium_triggers(source)
        if not triggers:
            return Outcome()
        missing = missing_functions(source, "medium")
        if not missing:
            return Outcome(True)
        node, what = triggers[0]
        return Outcome(True, [Finding(node.line, node.col, f"{what} makes this a medium script, which also needs "
                                                           + ", ".join(f"`{m}`" for m in missing))])


class Tir003(Rule):
    """A small script uses the small log: `readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"` and the small `log`."""

    id = "BSH-TIR-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or tier_of(source, config.max_small_lines, config.max_medium_lines) != "small":
            return Outcome()
        findings = []
        if not self._has_run_log(tree):
            findings.append(Finding(1, 1, 'a small script has `readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"`'))
        log = functions(source).get("log")
        if log is not None and not matches(source, log, "log.small"):
            findings.append(Finding(log.line, log.col, "`log` is not the small form"))
        return Outcome(True, findings)

    @staticmethod
    def _has_run_log(tree) -> bool:
        return any(n.kind == "simple" and not n.assigns and words_of(n) == SMALL_RUN_LOG for n in tree.script.body)


class Tir004(Rule):
    """A small script's `main` is one `case "${1:-}" in` with `-h | --help`, `-*` and `*` branches (definition 12)."""

    id = "BSH-TIR-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """A small script's `main` is one `case "${1:-}" in` with three branches: `-h | --help` is `usage` alone,
        `-*` is the canonical `die 2`, and `*` runs the script."""
        main = functions(source).get("main")
        if main is None or tier_of(source, config.max_small_lines, config.max_medium_lines) != "small":
            return Outcome()
        finding = self._shape_finding(main)
        return Outcome(True, [finding] if finding is not None else [])

    @staticmethod
    def _shape_finding(main):
        """The first way a small `main` departs from the one `case` with three branches, or None."""
        body = Tir004._main_body(main)
        if len(body) != 1 or body[0].kind != "case" or body[0].subject.text != '"${1:-}"':
            return Finding(main.line, main.col, 'a small `main` is one `case "${1:-}" in` and nothing else')
        case = body[0]
        if [[p.text for p in b.patterns] for b in case.branches] != [["-h", "--help"], ["-*"], ["*"]]:
            return Finding(case.line, case.col, "a small `main` has three branches: `-h | --help`, `-*` and `*`")
        return Tir004._branch_finding(*case.branches)

    @staticmethod
    def _main_body(main) -> list:
        return list(main.body_node.body) if main.body_node is not None and main.body_node.kind == "group" else []

    @staticmethod
    def _branch_finding(help_branch, unknown, default):
        if [words_of(s) for s in help_branch.body] != [["usage"]]:
            return Finding(help_branch.line, help_branch.col, "the `-h | --help` branch is `usage` alone")
        if not Tir004._dies_with_message(unknown):
            return Finding(unknown.line, unknown.col, 'the `-*` branch is `die 2 "unknown option: ${1} (try --help)"`')
        if not default.body:
            return Finding(default.line, default.col, "the `*` branch runs the script")
        return None

    @staticmethod
    def _dies_with_message(unknown) -> bool:
        return (len(unknown.body) == 1 and unknown.body[0].kind == "simple"
                and [w.text for w in unknown.body[0].words_] == ["die", "2", SMALL_MAIN_MESSAGE])
