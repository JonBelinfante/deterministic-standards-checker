# python-kind: library
"""CLI: the command-line contract (CLI-001 to CLI-009)."""
from __future__ import annotations

__all__ = [
    "Cli001",
    "Cli002",
    "Cli003",
    "Cli004",
    "Cli005",
    "Cli006",
    "Cli007",
    "Cli008",
    "Cli009",
    "LONG_OPTION",
    "SECOND_ARGUMENT",
    "SHORT_OPTION",
]

import re

from bashcheck.blocks import functions, in_version_guard, matches
from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.options import argument_case, branch_text
from bashcheck.outline import CaseBranch, Node, Outline, Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_function,
    expansions,
    param_name,
    words_of,
)
from bashcheck.tier import tier_of

_DIE_WORDS = 3
_DIGIT_RUN = re.compile(r"\d+")
_LOWEST_EXIT = 3
_HIGHEST_EXIT = 125

_MAIN = "main"
_END = "--"
_OPTIONS = "-*"
_OTHERS = "*"

_LONG_HELP = "--help"
_SHORT_HELP = "-h"
_USAGE_STATUS = "2"
_DIE = "die"
_LOG = "log"
_SIMPLE = "simple"
_USAGE = "usage"

LONG_OPTION = re.compile(r"^--[a-z][a-z0-9]*(-[a-z0-9]+)*$")
SHORT_OPTION = re.compile(r"^-[A-Za-z]$")
SECOND_ARGUMENT = re.compile(r"\$\{?2\b")


def _statement(node: Node, *words: str) -> bool:
    return (
        node.kind == _SIMPLE
        and not node.assigns
        and words_of(node) == list(words)
    )


def _argument_case_of(source: SourceFile) -> Node | None:
    """The argument `case` of `main`.

    The argument `case` of `main`, or None when there is no `main` or no
    such `case`.

    Args:
        source: The file being judged.

    Returns:
        The `case`, or None when there is no `main` or no such `case`.
    """
    main = functions(source).get(_MAIN)
    return argument_case(main) if main is not None else None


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


def _checks_a_value(node: Node | None) -> bool:
    """Whether a statement is the canonical value check.

    Whether a statement is the canonical value check, `(( $# >= 2 )) ||
    die 2 "message"`.

    Args:
        node: The statement.

    Returns:
        True for `(( $# >= 2 )) || die 2 "message"`.
    """
    if (
        node is None
        or node.kind != "andor"
        or node.ops != ["||"]
        or len(node.items) != 2
    ):
        return False
    test, fail = node.items
    return (
        test.kind == "arith"
        and test.text.strip() == "$# >= 2"
        and _dies_with_2(fail)
    )


def _dies_with_2(fail: Node) -> bool:
    """`die 2 "message"` with a literal message.

    Args:
        fail: The command to run on failure.

    Returns:
        True for that command.
    """
    return (
        fail.kind == _SIMPLE
        and len(fail.words_) == _DIE_WORDS
        and command_name(fail) == _DIE
        and fail.words_[1].text == _USAGE_STATUS
        and fail.words_[2].static_value() is not None
    )


class Cli004(Rule):
    """An option's value is checked to be present before it is read.

    An option that takes a value checks one is present before reading it
    (definition 10).
    """

    rule_id = "BSH-CLI-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CLI-004.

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
            if not SECOND_ARGUMENT.search(branch_text(branch)):
                continue
            outcome.applicable = True
            first = branch.body[0] if branch.body else None
            if not _checks_a_value(first):
                where = first or branch
                outcome.findings.append(
                    Finding(
                        where.line,
                        where.col,
                        "the first line of this option is not `(( "
                        "$# >= 2 )) || die 2 '...'`",
                    )
                )
        return outcome


def _exit_constants(
    tree: Outline, listed: str, outcome: Outcome
) -> dict[str, str]:
    """The `readonly EXIT_*` constants, checking each as it is read.

    The `readonly EXIT_*` constants (name -> number). Bad values and
    codes missing from the header are findings.

    Args:
        tree: The parsed script.
        listed: The exit codes the header lists.
        outcome: The outcome, to which bad values and unlisted codes are
            added.

    Returns:
        A mapping of name to number.
    """
    constants = {}
    for node in tree.script.body:
        if node.kind != _SIMPLE or command_name(node) != "readonly":
            continue
        for word in assignment_words(node):
            name = assigned_name(word)
            if not name.startswith("EXIT_"):
                continue
            outcome.applicable = True
            number, found = _exit_value(word, name, listed)
            outcome.findings += found
            if number:
                constants[name] = number
    return constants


def _exit_value(
    word: Word, name: str, listed: str
) -> tuple[str, list[Finding]]:
    """The number of one `EXIT_*` assignment, and what is wrong with it.

    (the number, findings) for one `EXIT_*` assignment; the number is ""
    when it is not from 3 to 125.

    Args:
        word: The assignment word.
        name: The constant's name.
        listed: The exit codes the header lists.

    Returns:
        The number (empty if not from 3 to 125) and the findings.
    """
    value = word.static_value()
    number = value.split("=", 1)[1] if value and "=" in value else ""
    if not (number.isdigit() and _LOWEST_EXIT <= int(number) <= _HIGHEST_EXIT):
        return "", [
            Finding(
                word.line,
                word.col,
                f"`{name}` is a whole number from 3 to 125",
            )
        ]
    if number not in _DIGIT_RUN.findall(listed):
        return number, [
            Finding(
                word.line,
                word.col,
                f"exit code {number} is not listed in the header",
            )
        ]
    return number, []


def _exit_status_findings(
    node: Node, constants: dict[str, str]
) -> list[Finding]:
    """Check the status of an `exit` or `return`.

    An `exit` or `return` whose status is not 0, 1, 2 or an `EXIT_`
    constant (or `status` inside `die`).

    Args:
        node: The `exit` or `return`.
        constants: The `EXIT_` constants.

    Returns:
        The findings.
    """
    if len(node.words_) < 2:
        return []
    arg = node.words_[1]
    value = arg.static_value()
    if value in ("0", "1", _USAGE_STATUS) or _is_named_status(
        node, arg, value, constants
    ):
        return []
    return [
        Finding(
            arg.line,
            arg.col,
            f"`{command_name(node)} {arg.text}` is not 0, 1, 2 or "
            "an `EXIT_` constant",
        )
    ]


def _is_named_status(
    node: Node, arg: Word, value: str | None, constants: dict[str, str]
) -> bool:
    """The status is one `EXIT_` constant, or `status` inside `die`.

    Args:
        node: The `exit` or `return`.
        arg: Its status argument.
        value: The literal value of the argument.
        constants: The `EXIT_` constants.

    Returns:
        True when it is.
    """
    names = [param_name(name) for name in expansions(arg)]
    return (
        value is None
        and len(names) == 1
        and (
            names[0] in constants
            or (names[0] == "status" and enclosing_function(node) == _DIE)
        )
    )


class Cli005(TreeRule):
    """Exit codes are 0, 1, 2 and listed `EXIT_<NAME>` constants.

    Exit codes: 0, 1, 2, and `readonly EXIT_<NAME>` constants from 3 to
    125 listed in the header.
    """

    rule_id = "BSH-CLI-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CLI-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        header = header_of(source)
        listed = (
            header.field("Exit codes").value
            if header.field("Exit codes")
            else ""
        )
        outcome = Outcome()
        constants = _exit_constants(tree, listed, outcome)
        for node in calls(tree):
            if command_name(node) in ("exit", "return"):
                outcome.applicable = True
                outcome.findings += _exit_status_findings(node, constants)
        return outcome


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
            tier_of(source, config.max_small_lines, config.max_medium_lines)
            == "small"
        )
        return Outcome(
            True,
            findings
            + _function_findings(source, functions(source), small=small),
        )
