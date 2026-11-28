"""CLI: the command-line contract (CLI-001 to CLI-009)."""
from __future__ import annotations

import re
from typing import Optional

from ..blocks import functions, in_version_guard, matches
from ..commands import calls, command_name
from ..config import Thresholds
from ..header import executable_tree, header_of
from ..options import argument_case, branch_text
from ..outline import Node, Outline
from ..sources import SourceFile
from ..statements import assigned_name, assignment_words, enclosing_function, expansions, param_name, words_of
from ..tier import tier_of
from .base import Finding, Outcome, Rule, TreeRule

LONG_OPTION = re.compile(r"^--[a-z][a-z0-9]*(-[a-z0-9]+)*$")
SHORT_OPTION = re.compile(r"^-[A-Za-z]$")
SECOND_ARGUMENT = re.compile(r"\$\{?2\b")


def _statement(node: Node, *words: str) -> bool:
    return node.kind == "simple" and not node.assigns and words_of(node) == list(words)


def _argument_case_of(source: SourceFile) -> Optional[Node]:
    """The argument `case` of `main`, or None when there is no `main` or no such `case`."""
    main = functions(source).get("main")
    return argument_case(main) if main is not None else None


class Cli001(Rule):
    """`main` handles `-h` and `--help` by calling `usage` and returning 0 (definition 9)."""

    id = "BSH-CLI-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """`main` has a `-h | --help` branch in its argument `case`. Inside the argument loop the branch is `usage`
        then `return 0`; in the small form it is `usage` alone."""
        main = functions(source).get("main")
        if main is None:
            return Outcome()
        case = argument_case(main)
        branch = self._help_branch(case)
        if branch is None:
            return Outcome(True, [Finding(main.line, main.col, "`main` has no `-h | --help` branch")])
        in_loop = any(a.kind in ("while", "until") for a in _ancestors(case, main))
        expected = [["usage"], ["return", "0"]] if in_loop else [["usage"]]
        if self._body_differs(branch, expected):
            text = "`usage` then `return 0`" if in_loop else "`usage` alone"
            return Outcome(True, [Finding(branch.line, branch.col, f"the `-h | --help` branch is {text}")])
        return Outcome(True)

    @staticmethod
    def _help_branch(case: Optional[Node]) -> Optional[Node]:
        return next((b for b in case.branches if sorted(p.text for p in b.patterns) == ["--help", "-h"]), None) if case else None

    @staticmethod
    def _body_differs(branch: Node, expected: list) -> bool:
        return [words_of(s) for s in branch.body] != expected or any(s.assigns for s in branch.body)


def _ancestors(node: Node, stop: Node):
    p = node.parent
    while p is not None and p is not stop:
        yield p
        p = p.parent


class Cli002(Rule):
    """Arguments are parsed in `main` with `while (( $# > 0 )); do case "${1}" in ... esac; done`. No `getopts`."""

    id = "BSH-CLI-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Report `getopts` (it cannot read long options), and report a `main` that does not read its arguments
        with `while (( $# > 0 )); do case "${1}" in`."""
        tree = source.outline
        main = functions(source).get("main")
        if tree is None or main is None:
            return Outcome()
        findings = [Finding(n.line, n.col, "`getopts` cannot read long options; use the `while` and `case` loop")
                    for n in calls(tree) if command_name(n) == "getopts"]
        if not self._reads_arguments(main):
            findings.append(Finding(main.line, main.col, 'arguments are not read with `while (( $# > 0 )); do case "${1}" in`'))
        return Outcome(True, sorted(findings, key=lambda f: (f.line, f.column)))

    @staticmethod
    def _reads_arguments(main: Node) -> bool:
        """`main` holds `while (( $# > 0 ))` whose body is one `case "${1}" in`."""
        loop = Cli002._argument_loop(main)
        return loop is not None and len(loop.body) == 1 and loop.body[0].kind == "case" and loop.body[0].subject.text == '"${1}"'

    @staticmethod
    def _argument_loop(main: Node) -> Optional[Node]:
        return next((n for n in main.walk() if n.kind == "while" and len(n.cond) == 1 and n.cond[0].kind == "arith"
                     and n.cond[0].text.strip() == "$# > 0"), None)


class Cli003(Rule):
    """The argument `case` has `-h | --help`, `--` (shift, then break), `-*` and `*` branches; the last two `die 2`."""

    id = "BSH-CLI-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The argument `case` has the four standard branches, `-h | --help`, `--`, `-*` and `*`. The `--` branch
        is `shift` then `break`; the other two end in `die 2 ...`."""
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        findings = []
        by_pattern = {tuple(p.text for p in b.patterns): b for b in case.branches}
        for patterns in (("-h", "--help"), ("--",), ("-*",), ("*",)):
            findings += self._branch_findings(case, by_pattern, patterns)
        return Outcome(True, findings)

    @staticmethod
    def _branch_findings(case: Node, by_pattern: dict, patterns: tuple) -> list[Finding]:
        branch = by_pattern.get(patterns) or (by_pattern.get(patterns[::-1]) if len(patterns) == 2 else None)
        label = " | ".join(patterns)
        if branch is None:
            return [Finding(case.line, case.col, f"the argument `case` has no `{label}` branch")]
        return Cli003._body_findings(branch, patterns, label)

    @staticmethod
    def _body_findings(branch: Node, patterns: tuple, label: str) -> list[Finding]:
        """The `--` branch is `shift` then `break`; the `-*` and `*` branches are `die 2 ...`."""
        bodies = [words_of(s) for s in branch.body]
        if patterns == ("--",) and bodies != [["shift"], ["break"]]:
            return [Finding(branch.line, branch.col, "the `--` branch is `shift` then `break`")]
        if patterns in (("-*",), ("*",)) and not (len(bodies) == 1 and bodies[0][:2] == ["die", "2"]):
            return [Finding(branch.line, branch.col, f"the `{label}` branch is `die 2 ...`")]
        return []


class Cli004(Rule):
    """An option that takes a value checks one is present before reading it (definition 10)."""

    id = "BSH-CLI-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        outcome = Outcome()
        for branch in case.branches:
            if not SECOND_ARGUMENT.search(branch_text(branch)):
                continue
            outcome.applicable = True
            first = branch.body[0] if branch.body else None
            if not self._checks_a_value(first):
                where = first or branch
                outcome.findings.append(Finding(where.line, where.col, "the first line of this option is not `(( $# >= 2 )) || die 2 '...'`"))
        return outcome

    @staticmethod
    def _checks_a_value(node: Optional[Node]) -> bool:
        """Whether a statement is the canonical value check, `(( $# >= 2 )) || die 2 "message"`."""
        if node is None or node.kind != "andor" or node.ops != ["||"] or len(node.items) != 2:
            return False
        test, fail = node.items
        return test.kind == "arith" and test.text.strip() == "$# >= 2" and Cli004._dies_with_2(fail)

    @staticmethod
    def _dies_with_2(fail: Node) -> bool:
        """`die 2 "message"` with a literal message."""
        return (fail.kind == "simple" and len(fail.words_) == 3 and command_name(fail) == "die" and fail.words_[1].text == "2"
                and fail.words_[2].static_value() is not None)


class Cli005(TreeRule):
    """Exit codes: 0, 1, 2, and `readonly EXIT_<NAME>` constants from 3 to 125 listed in the header."""

    id = "BSH-CLI-005"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        header = header_of(source)
        listed = (header.field("Exit codes").value if header.field("Exit codes") else "")
        outcome = Outcome()
        constants = self._exit_constants(tree, listed, outcome)
        for node in calls(tree):
            if command_name(node) in ("exit", "return"):
                outcome.applicable = True
                outcome.findings += self._exit_status_findings(node, constants)
        return outcome

    @staticmethod
    def _exit_constants(tree: Outline, listed: str, outcome: Outcome) -> dict:
        """The `readonly EXIT_*` constants (name -> number). Bad values and codes missing from the header are findings."""
        constants = {}
        for node in tree.script.body:
            if node.kind != "simple" or command_name(node) != "readonly":
                continue
            for w in assignment_words(node):
                name = assigned_name(w)
                if not name.startswith("EXIT_"):
                    continue
                outcome.applicable = True
                number, found = Cli005._exit_value(w, name, listed)
                outcome.findings += found
                if number:
                    constants[name] = number
        return constants

    @staticmethod
    def _exit_value(w, name: str, listed: str) -> tuple:
        """(the number, findings) for one `EXIT_*` assignment; the number is "" when it is not from 3 to 125."""
        value = w.static_value()
        number = value.split("=", 1)[1] if value and "=" in value else ""
        if not (number.isdigit() and 3 <= int(number) <= 125):
            return "", [Finding(w.line, w.col, f"`{name}` is a whole number from 3 to 125")]
        if not re.search(r"(?<!\d)%s(?!\d)" % number, listed):
            return number, [Finding(w.line, w.col, f"exit code {number} is not listed in the header")]
        return number, []

    @staticmethod
    def _exit_status_findings(node: Node, constants: dict) -> list[Finding]:
        """An `exit` or `return` whose status is not 0, 1, 2 or an `EXIT_` constant (or `status` inside `die`)."""
        if len(node.words_) < 2:
            return []
        arg = node.words_[1]
        value = arg.static_value()
        if value in ("0", "1", "2") or Cli005._is_named_status(node, arg, value, constants):
            return []
        return [Finding(arg.line, arg.col, f"`{command_name(node)} {arg.text}` is not 0, 1, 2 or an `EXIT_` constant")]


    @staticmethod
    def _is_named_status(node: Node, arg, value: Optional[str], constants: dict) -> bool:
        """The status is one `EXIT_` constant, or `status` inside `die`."""
        names = [param_name(p) for p in expansions(arg)]
        return value is None and len(names) == 1 and (names[0] in constants or (
            names[0] == "status" and enclosing_function(node) == "die"))


class Cli006(TreeRule):
    """Diagnostics go to standard error only from inside `log` and `end_run_log` (and the version guard)."""

    id = "BSH-CLI-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Report a redirection to standard error (`>&2`, `1>&2`, `> /dev/stderr`) anywhere but inside `log`,
        `end_run_log` (which says where the log is) or the version guard."""
        outcome = Outcome()
        for node in tree.walk():
            for r in node.redirs:
                if not self._to_stderr(r):
                    continue
                outcome.applicable = True
                if enclosing_function(node) not in ("log", "end_run_log") and not in_version_guard(node):
                    outcome.findings.append(Finding(r.line, r.col, "output goes to standard error outside `log`"))
        return outcome

    @staticmethod
    def _to_stderr(r) -> bool:
        """`>&2`, `1>&2`, `> /dev/stderr` or `>> /dev/stderr`."""
        return (r.op == ">&" and r.target is not None and r.target.text == "2" and r.fd in (None, "1")) or (
            r.op in (">", ">>") and r.target is not None and r.target.text == "/dev/stderr")


class Cli007(TreeRule):
    """`exit` appears only inside `die` (and the version guard)."""

    id = "BSH-CLI-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) != "exit":
                continue
            outcome.applicable = True
            if enclosing_function(node) != "die" and not in_version_guard(node):
                outcome.findings.append(Finding(node.line, node.col, "`exit` is only for `die`; use `return`"))
        return outcome


class Cli008(Rule):
    """Every option has a long form; `-h` is reserved (definition 11)."""

    id = "BSH-CLI-008"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Each option branch of the argument `case` has a long form like `--keep-days` and at most one short form.
        `-h` is reserved for help. The help, `--`, `-*` and `*` branches are not options."""
        case = _argument_case_of(source)
        if case is None:
            return Outcome()
        outcome = Outcome()
        for branch in case.branches:
            patterns = [p.text for p in branch.patterns]
            if not self._is_option(patterns):
                continue
            outcome.applicable = True
            if not self._well_formed(patterns):
                outcome.findings.append(Finding(branch.line, branch.col, "an option needs a long form like `--keep-days`, and at most one short form (`-h` is for help)"))
        return outcome

    @staticmethod
    def _is_option(patterns: list[str]) -> bool:
        """An option branch: not the help, `--`, `-*` or `*` branch, and with a pattern that starts with `-`."""
        standard = patterns in (["-h", "--help"], ["--help", "-h"]) or len(patterns) == 1 and patterns[0] in ("--", "-*", "*")
        return not standard and any(p.startswith("-") for p in patterns)

    @staticmethod
    def _well_formed(patterns: list[str]) -> bool:
        """One long form or more, at most one short form, nothing else, and not `-h`."""
        longs = [p for p in patterns if LONG_OPTION.match(p)]
        shorts = [p for p in patterns if SHORT_OPTION.match(p)]
        return not (not longs or len(longs) + len(shorts) != len(patterns) or len(shorts) > 1 or "-h" in patterns)


class Cli009(Rule):
    """`SCRIPT_NAME`, `log`, `die` and `usage` are present in the canonical form."""

    id = "BSH-CLI-009"
    SCRIPT_NAME = ["readonly", 'SCRIPT_NAME="${0##*/}"']

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """An executable declares `readonly SCRIPT_NAME="${0##*/}"`, and its `log`, `die` and `usage` are the
        canonical text (`log` is not required in a small script)."""
        tree = executable_tree(source)
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        if not any(_statement(n, *self.SCRIPT_NAME) for n in tree.script.body):
            findings.append(Finding(1, 1, 'the script has no `readonly SCRIPT_NAME="${0##*/}"`'))
        small = tier_of(source, config.max_small_lines, config.max_medium_lines) == "small"
        return Outcome(True, findings + self._function_findings(source, functions(source), small))

    @staticmethod
    def _function_findings(source: SourceFile, fns: dict, small: bool) -> list[Finding]:
        """`log` (not needed in a small script), `die` and `usage` are the canonical text when present."""
        findings = []
        if "log" in fns and not small and not matches(source, fns["log"], "log"):
            findings.append(Finding(fns["log"].line, fns["log"].col, "`log` is not the canonical text"))
        if "die" in fns and not matches(source, fns["die"], "die"):
            findings.append(Finding(fns["die"].line, fns["die"].col, "`die` is not the canonical text"))
        if "usage" in fns and not Cli009._canonical_usage(fns["usage"]):
            findings.append(Finding(fns["usage"].line, fns["usage"].col, "`usage` is not one `cat` of a quoted `USAGE` here-document"))
        return findings

    @staticmethod
    def _canonical_usage(fn: Node) -> bool:
        body = fn.body_node.body if fn.body_node is not None and fn.body_node.kind == "group" else []
        if len(body) != 1 or body[0].kind != "simple" or words_of(body[0]) != ["cat"]:
            return False
        return Cli009._quoted_usage_heredoc(body[0].redirs)

    @staticmethod
    def _quoted_usage_heredoc(redirs) -> bool:
        return len(redirs) == 1 and redirs[0].heredoc is not None and redirs[0].heredoc["delimiter"] == "USAGE" \
            and redirs[0].heredoc["quoted"] and redirs[0].op == "<<"
