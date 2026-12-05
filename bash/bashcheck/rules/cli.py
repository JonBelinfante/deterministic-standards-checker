# python-kind: library
"""CLI: the command-line contract (CLI-001 to CLI-003)."""
from __future__ import annotations

__all__ = ["Cli001", "Cli002", "Cli003"]

from bashcheck.blocks import functions
from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.options import argument_case
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import CaseBranch, Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.cli_shared import (
    _DIE,
    _END,
    _LONG_HELP,
    _MAIN,
    _OPTIONS,
    _OTHERS,
    _SHORT_HELP,
    _USAGE,
    _USAGE_STATUS,
    _argument_case_of,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of


def _help_branch(case: Node | None) -> Node | None:
    return (
        next(
            (
                branch
                for branch in case.branches
                if sorted(pattern.text for pattern in branch.patterns)
                == [_LONG_HELP, _SHORT_HELP]
            ),
            None,
        )
        if case
        else None
    )


def _body_differs(branch: Node, expected: list[list[str]]) -> bool:
    return [words_of(node) for node in branch.body] != expected or any(
        node.assigns for node in branch.body
    )


class Cli001(Rule):
    """`main` handles `-h` and `--help` with `usage`.

    `main` handles `-h` and `--help` by calling `usage` and returning 0
    (definition 9).
    """

    rule_id = "BSH-CLI-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-001.

        `main` has a `-h | --help` branch in its argument `case`. Inside
        the argument loop the branch is `usage` then `return 0`; in the
        small form it is `usage` alone.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """

        main = functions(source).get(_MAIN)
        if main is None:
            return Outcome()
        finding = _help_finding(main)
        return Outcome(True, [] if finding is None else [finding])


def _help_finding(main: Node) -> Finding | None:
    """What is wrong with the help branch of `main`, if anything.

    Args:
        main: The `main` function.

    Returns:
        The finding, or None.
    """
    case = argument_case(main)
    branch = _help_branch(case)
    if branch is None:
        return Finding(
            main.line, main.col, "`main` has no `-h | --help` branch"
        )
    in_loop = any(
        ancestor.kind in ("while", "until")
        for ancestor in _ancestors(case, main)
    )
    expected = [[_USAGE], ["return", "0"]] if in_loop else [[_USAGE]]
    if not _body_differs(branch, expected):
        return None
    text = "`usage` then `return 0`" if in_loop else "`usage` alone"
    return Finding(
        branch.line, branch.col, f"the `-h | --help` branch is {text}"
    )


def _ancestors(node: Node, stop: Node):
    parent = node.parent
    while parent is not None and parent is not stop:
        yield parent
        parent = parent.parent


def _reads_arguments(main: Node) -> bool:
    """Whether `main` reads its arguments in the standard loop.

    `main` holds `while (( $# > 0 ))` whose body is one `case "${1}"
    in`.

    Args:
        main: The `main` function.

    Returns:
        True when it does.
    """
    loop = _argument_loop(main)
    return (
        loop is not None
        and len(loop.body) == 1
        and loop.body[0].kind == "case"
        and loop.body[0].subject.text == '"${1}"'
    )


def _argument_loop(main: Node) -> Node | None:
    return next(
        (
            node
            for node in main.walk()
            if node.kind == "while"
            and len(node.cond) == 1
            and node.cond[0].kind == "arith"
            and node.cond[0].text.strip() == "$# > 0"
        ),
        None,
    )


class Cli002(Rule):
    """Arguments are parsed in `main` by a `while` and `case` loop.

    Arguments are parsed in `main` with `while (( $# > 0 )); do case
    "${1}" in ... esac; done`. No `getopts`.
    """

    rule_id = "BSH-CLI-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-002.

        Report `getopts` (it cannot read long options), and report a
        `main` that does not read its arguments with `while (( $# > 0
        )); do case "${1}" in`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """

        tree = source.outline
        main = functions(source).get(_MAIN)
        if tree is None or main is None:
            return Outcome()
        findings = _getopts_findings(tree)
        if not _reads_arguments(main):
            findings.append(
                Finding(
                    main.line,
                    main.col,
                    "arguments are not read with `while (( $# > 0 "
                    ')); do case "${1}" in`',
                )
            )
        return Outcome(
            True,
            sorted(
                findings, key=lambda finding: (finding.line, finding.column)
            ),
        )


def _getopts_findings(tree: Outline) -> list[Finding]:
    """A finding for each `getopts`.

    Args:
        tree: The parsed script.

    Returns:
        The findings.
    """
    return [
        Finding(
            node.line,
            node.col,
            "`getopts` cannot read long options; use the "
            "`while` and `case` loop",
        )
        for node in calls(tree)
        if command_name(node) == "getopts"
    ]


def _branch_findings(
    case: Node,
    by_pattern: dict[tuple[str, ...], CaseBranch],
    patterns: tuple[str, ...],
) -> list[Finding]:
    branch = by_pattern.get(patterns) or (
        by_pattern.get(patterns[::-1]) if len(patterns) == 2 else None
    )
    label = " | ".join(patterns)
    if branch is None:
        return [
            Finding(
                case.line,
                case.col,
                f"the argument `case` has no `{label}` branch",
            )
        ]
    return _body_findings(branch, patterns, label)


def _body_findings(
    branch: Node, patterns: tuple[str, ...], label: str
) -> list[Finding]:
    """Check the body of the `--`, `-*` or `*` branch.

    The `--` branch is `shift` then `break`; the `-*` and `*` branches
    are `die 2 ...`.

    Args:
        branch: The case branch.
        patterns: The branch's patterns.
        label: Which of the three branches it is.

    Returns:
        The findings.
    """
    bodies = [words_of(node) for node in branch.body]
    if patterns == (_END,) and bodies != [["shift"], ["break"]]:
        return [
            Finding(
                branch.line,
                branch.col,
                "the `--` branch is `shift` then `break`",
            )
        ]
    if patterns in ((_OPTIONS,), (_OTHERS,)) and not (
        len(bodies) == 1 and bodies[0][:2] == [_DIE, _USAGE_STATUS]
    ):
        return [
            Finding(
                branch.line, branch.col, f"the `{label}` branch is `die 2 ...`"
            )
        ]
    return []


class Cli003(Rule):
    """The argument `case` has the four standard branches.

    The argument `case` has `-h | --help`, `--` (shift, then break),
    `-*` and `*` branches; the last two `die 2`.
    """

    rule_id = "BSH-CLI-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-003.

        The argument `case` has the four standard branches, `-h |
        --help`, `--`, `-*` and `*`. The `--` branch is `shift` then
        `break`; the other two end in `die 2 ...`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        findings = []
        by_pattern = {
            tuple(pattern.text for pattern in branch.patterns): branch
            for branch in case.branches
        }
        for patterns in (
            (_SHORT_HELP, _LONG_HELP),
            (_END,),
            (_OPTIONS,),
            (_OTHERS,),
        ):
            findings += _branch_findings(case, by_pattern, patterns)
        return Outcome(True, findings)
