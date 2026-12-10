# python-kind: library
"""TIR: script tiers (TIR-001 to TIR-004).

The tier itself is worked out in bashcheck/tier.py. These rules check
that a script carries the template its tier needs.
"""
from __future__ import annotations

__all__ = [
    "SMALL_MAIN_MESSAGE",
    "SMALL_RUN_LOG",
    "Tir001",
    "Tir002",
    "Tir003",
    "Tir004",
]

from bashcheck.blocks import functions, matches
from bashcheck.config import Thresholds
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of
from bashcheck.tier import (
    medium_triggers,
    missing_functions,
    own_code_lines,
    tier_of,
)

_SMALL = "small"

SMALL_MAIN_MESSAGE = '"unknown option: ${1} (try --help)"'
SMALL_RUN_LOG = ["readonly", 'RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"']


class Tir001(Rule):
    """A script too long for the small tier carries a larger template.

    It carries the template of the tier its own size gives it.
    """

    rule_id = "BSH-TIR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-TIR-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tier = tier_of(
            source, config.tiers.max_small_lines, config.tiers.max_medium_lines
        )
        if tier is None:
            return Outcome()
        lines = own_code_lines(source)
        by_size = (
            "large"
            if lines > config.tiers.max_medium_lines
            else "medium" if lines > config.tiers.max_small_lines else _SMALL
        )
        if by_size == _SMALL:
            return Outcome()
        missing = missing_functions(source, by_size)
        if missing:
            return Outcome(
                True,
                [
                    Finding(
                        1,
                        1,
                        f"{lines} lines of own code make this a "
                        f"{by_size} script, which also needs "
                        + ", ".join(f"`{name}`" for name in missing),
                    )
                ],
            )
        return Outcome(True)


class Tir002(Rule):
    """A script with `mktemp`, a `trap` or a valued option is not small.

    It carries the medium template.
    """

    rule_id = "BSH-TIR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-TIR-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tier = tier_of(
            source, config.tiers.max_small_lines, config.tiers.max_medium_lines
        )
        if tier is None:
            return Outcome()
        triggers = medium_triggers(source)
        if not triggers:
            return Outcome()
        missing = missing_functions(source, "medium")
        if not missing:
            return Outcome(True)
        line, column, what = triggers[0]
        return Outcome(
            True,
            [
                Finding(
                    line,
                    column,
                    f"{what} makes this a medium script, which also needs "
                    + ", ".join(f"`{name}`" for name in missing),
                )
            ],
        )


def _has_run_log(tree) -> bool:
    return any(
        node.kind == "simple"
        and not node.assigns
        and words_of(node) == SMALL_RUN_LOG
        for node in tree.script.body
    )


class Tir003(Rule):
    """A small script uses the small log.

    That is `readonly RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"` and
    the small `log`.
    """

    rule_id = "BSH-TIR-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-TIR-003.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if (
            tree is None
            or tier_of(
                source,
                config.tiers.max_small_lines,
                config.tiers.max_medium_lines,
            )
            != _SMALL
        ):
            return Outcome()
        findings = []
        if not _has_run_log(tree):
            findings.append(
                Finding(
                    1,
                    1,
                    "a small script has `readonly "
                    'RUN_LOG="${RUN_LOG_DIR}/${SCRIPT_NAME}.log"`',
                )
            )
        log = functions(source).get("log")
        if log is not None and not matches(source, log, "log.small"):
            findings.append(
                Finding(log.line, log.col, "`log` is not the small form")
            )
        return Outcome(True, findings)


def _shape_finding(main):
    """The first way a small `main` departs from the required `case`.

    Args:
        main: The `main` function.

    Returns:
        The finding, or None.
    """
    body = _main_body(main)
    if (
        len(body) != 1
        or body[0].kind != "case"
        or body[0].subject.text != '"${1:-}"'
    ):
        return Finding(
            main.line,
            main.col,
            'a small `main` is one `case "${1:-}" in` and nothing else',
        )
    case = body[0]
    if [
        [pattern.text for pattern in branch.patterns]
        for branch in case.branches
    ] != [["-h", "--help"], ["-*"], ["*"]]:
        return Finding(
            case.line,
            case.col,
            "a small `main` has three branches: `-h | --help`, `-*` and `*`",
        )
    return _branch_finding(*case.branches)


def _main_body(main) -> list[Node]:
    return (
        list(main.body_node.body)
        if main.body_node is not None and main.body_node.kind == "group"
        else []
    )


def _branch_finding(help_branch, unknown, default):
    if [words_of(node) for node in help_branch.body] != [["usage"]]:
        return Finding(
            help_branch.line,
            help_branch.col,
            "the `-h | --help` branch is `usage` alone",
        )
    if not _dies_with_message(unknown):
        return Finding(
            unknown.line,
            unknown.col,
            'the `-*` branch is `die 2 "unknown option: ${1} (try --help)"`',
        )
    if not default.body:
        return Finding(
            default.line, default.col, "the `*` branch runs the script"
        )
    return None


def _dies_with_message(unknown) -> bool:
    return (
        len(unknown.body) == 1
        and unknown.body[0].kind == "simple"
        and [word.text for word in unknown.body[0].words_]
        == ["die", "2", SMALL_MAIN_MESSAGE]
    )


class Tir004(Rule):
    """A small `main` is one `case "${1:-}" in` of three branches.

    The branches are `-h | --help`, `-*` and `*` (definition 12).
    """

    rule_id = "BSH-TIR-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the shape of a small script's `main`.

        It is one `case "${1:-}" in` with three branches: `-h | --help`
        is `usage` alone, `-*` is the canonical `die 2`, and `*` runs
        the script.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        main = functions(source).get("main")
        if (
            main is None
            or tier_of(
                source,
                config.tiers.max_small_lines,
                config.tiers.max_medium_lines,
            )
            != _SMALL
        ):
            return Outcome()
        finding = _shape_finding(main)
        return Outcome(True, [finding] if finding is not None else [])
