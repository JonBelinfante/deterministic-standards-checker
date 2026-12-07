# python-kind: library
"""CLI: exit, option names, canonical code (CLI-006 to CLI-009)."""
from __future__ import annotations

__all__ = [
    "Cli006",
    "Cli007",
    "Cli008",
    "Cli009",
    "LONG_OPTION",
    "SHORT_OPTION",
]

import re

from bashcheck.blocks import functions, in_version_guard, matches
from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.cli_shared import (
    _DIE,
    _END,
    _LONG_HELP,
    _OPTIONS,
    _OTHERS,
    _SHORT_HELP,
    _SIMPLE,
    _USAGE,
    _USAGE_STATUS,
    _argument_case_of,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import enclosing_function, words_of
from bashcheck.tier import tier_of


_LOG = "log"

LONG_OPTION = re.compile(r"^--(?!.*--)[a-z][a-z0-9-]*(?<!-)$")

SHORT_OPTION = re.compile(r"^-[A-Za-z]$")


def _statement(node: Node, *words: str) -> bool:
    return (
        node.kind == _SIMPLE
        and not node.assigns
        and words_of(node) == list(words)
    )


def _to_stderr(redirect) -> bool:
    """Whether a redirection goes to standard error.

    `>&2`, `1>&2`, `> /dev/stderr` or `>> /dev/stderr`.

    Args:
        redirect: The redirection.

    Returns:
        True for `>&2`, `1>&2` and `/dev/stderr` targets.
    """
    return (
        redirect.op == ">&"
        and redirect.target is not None
        and redirect.target.text == _USAGE_STATUS
        and redirect.fd in (None, "1")
    ) or (
        redirect.op in (">", ">>")
        and redirect.target is not None
        and redirect.target.text == "/dev/stderr"
    )


class Cli006(TreeRule):
    """Only a few functions write diagnostics to standard error.

    Diagnostics go to standard error only from inside `log` and
    `end_run_log` (and the version guard).
    """

    rule_id = "BSH-CLI-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CLI-006.

        Report a redirection to standard error (`>&2`, `1>&2`, `>
        /dev/stderr`) anywhere but inside `log`, `end_run_log` (which
        says where the log is) or the version guard.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            for redirect in node.redirs:
                if not _to_stderr(redirect):
                    continue
                outcome.applicable = True
                if enclosing_function(node) not in (
                    _LOG,
                    "end_run_log",
                ) and not in_version_guard(node):
                    outcome.findings.append(
                        Finding(
                            redirect.line,
                            redirect.col,
                            "output goes to standard error outside `log`",
                        )
                    )
        return outcome


class Cli007(TreeRule):
    """`exit` appears only inside `die` (and the version guard)."""

    rule_id = "BSH-CLI-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CLI-007.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) != "exit":
                continue
            outcome.applicable = True
            if enclosing_function(node) != _DIE and not in_version_guard(node):
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        "`exit` is only for `die`; use `return`",
                    )
                )
        return outcome


def _is_option(patterns: list[str]) -> bool:
    """Whether a branch is an option branch.

    An option branch: not the help, `--`, `-*` or `*` branch, and with a
    pattern that starts with `-`.

    Args:
        patterns: The branch's patterns.

    Returns:
        True when it is not special and a pattern starts with `-`.
    """
    standard = (
        patterns in ([_SHORT_HELP, _LONG_HELP], [_LONG_HELP, _SHORT_HELP])
        or len(patterns) == 1
        and patterns[0] in (_END, _OPTIONS, _OTHERS)
    )
    return not standard and any(
        pattern.startswith("-") for pattern in patterns
    )


def _well_formed(patterns: list[str]) -> bool:
    """Whether an option branch's patterns are well formed.

    One long form or more, at most one short form, nothing else, and not
    `-h`.

    Args:
        patterns: The branch's patterns.

    Returns:
        True for long forms and at most one short form, not `-h`.
    """
    longs = [pattern for pattern in patterns if LONG_OPTION.match(pattern)]
    shorts = [pattern for pattern in patterns if SHORT_OPTION.match(pattern)]
    return not (
        not longs
        or len(longs) + len(shorts) != len(patterns)
        or len(shorts) > 1
        or _SHORT_HELP in patterns
    )


class Cli008(Rule):
    """Every option has a long form; `-h` is reserved.

    Every option has a long form; `-h` is reserved (definition 11).
    """

    rule_id = "BSH-CLI-008"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-008.

        Each option branch of the argument `case` has a long form like
        `--keep-days` and at most one short form. `-h` is reserved for
        help. The help, `--`, `-*` and `*` branches are not options.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        outcome = Outcome()
        for branch in case.branches:
            patterns = [pattern.text for pattern in branch.patterns]
            if not _is_option(patterns):
                continue
            outcome.applicable = True
            if not _well_formed(patterns):
                outcome.findings.append(
                    Finding(
                        branch.line,
                        branch.col,
                        "an option needs a long form like "
                        "`--keep-days`, and at most one short "
                        "form (`-h` is for help)",
                    )
                )
        return outcome


def _function_findings(
    source: SourceFile, fns: dict[str, Node], *, small: bool
) -> list[Finding]:
    """Check that `log`, `die` and `usage` are canonical when present.

    `log` (not needed in a small script), `die` and `usage` are the
    canonical text when present.

    Args:
        source: The file being judged.
        fns: The functions of the file, by name.
        small: Whether the script is small, so needs no `log`.

    Returns:
        The findings.
    """

    wrong = []
    if not small and _is_altered(source, fns, _LOG):
        wrong.append((_LOG, "`log` is not the canonical text"))
    if _is_altered(source, fns, _DIE):
        wrong.append((_DIE, "`die` is not the canonical text"))
    if _USAGE in fns and not _canonical_usage(fns[_USAGE]):
        wrong.append(
            (
                _USAGE,
                "`usage` is not one `cat` of a quoted `USAGE` here-document",
            )
        )
    return [
        Finding(fns[name].line, fns[name].col, text) for name, text in wrong
    ]


def _is_altered(source: SourceFile, fns: dict[str, Node], name: str) -> bool:
    """Whether a function is present but not in its canonical text.

    Args:
        source: The file being judged.
        fns: The functions of the file, by name.
        name: The function's name.

    Returns:
        True when it is present and differs.
    """
    return name in fns and not matches(source, fns[name], name)


def _canonical_usage(fn: Node) -> bool:
    body = (
        fn.body_node.body
        if fn.body_node is not None and fn.body_node.kind == "group"
        else []
    )
    if (
        len(body) != 1
        or body[0].kind != _SIMPLE
        or words_of(body[0]) != ["cat"]
    ):
        return False
    return _quoted_usage_heredoc(body[0].redirs)


def _quoted_usage_heredoc(redirs) -> bool:
    return (
        len(redirs) == 1
        and redirs[0].heredoc is not None
        and redirs[0].heredoc["delimiter"] == "USAGE"
        and redirs[0].heredoc["quoted"]
        and redirs[0].op == "<<"
    )


class Cli009(Rule):
    """The script name and the logging functions are canonical.

    `SCRIPT_NAME`, `log`, `die` and `usage` are present in the canonical
    form.
    """

    rule_id = "BSH-CLI-009"
    SCRIPT_NAME = ("readonly", 'SCRIPT_NAME="${0##*/}"')

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-009.

        An executable declares `readonly SCRIPT_NAME="${0##*/}"`, and
        its `log`, `die` and `usage` are the canonical text (`log` is
        not required in a small script).

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        if not any(
            _statement(node, *self.SCRIPT_NAME) for node in tree.script.body
        ):
            findings.append(
                Finding(
                    1, 1, 'the script has no `readonly SCRIPT_NAME="${0##*/}"`'
                )
            )
        small = (
            tier_of(
                source,
                config.tiers.max_small_lines,
                config.tiers.max_medium_lines,
            )
            == "small"
        )
        return Outcome(
            True,
            findings
            + _function_findings(source, functions(source), small=small),
        )
