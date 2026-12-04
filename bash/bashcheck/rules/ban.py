# python-kind: library
"""BAN: constructs the standard does not allow (BAN-001 to BAN-013)."""
from __future__ import annotations

__all__ = [
    "Ban001",
    "Ban002",
    "Ban003",
    "Ban004",
    "Ban005",
    "Ban006",
    "Ban007",
    "Ban008",
    "Ban009",
    "Ban010",
    "Ban011",
    "Ban012",
    "Ban013",
    "INDIRECT",
    "NAMEREF_OPTION",
    "READ_OPTIONS_WITH_A_VALUE",
    "SHELL_OPTIONS_WITH_VALUE",
    "runs_command_string",
]

from abc import abstractmethod
import re
from typing import Callable

from bashcheck.commands import (
    SHELLS,
    calls,
    command_name,
    effective_command,
    first_word,
    has_short_option,
    is_declaration,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.outline import Node, Outline, Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile

_WHOLE_SUBSCRIPT = re.compile(r"^\[[@*]\]|^[*@]$")

_SIMPLE = "simple"

_DASH = "-"


class _CommandBan(TreeRule):
    """A rule about certain simple commands.

    `subject` picks the commands the rule is about; a file with none has
    nothing to check, so the rule is not applicable. With no subject,
    every simple command is a subject, and the rule applies to any file
    that has a statement. `problem` returns what is wrong with a
    subject, or nothing.
    """

    def subject(self, node: Node) -> bool:
        """Say whether the rule judges a command.

        Args:
            node: The command.

        Returns:
            True unless a rule narrows it.
        """
        return True

    @abstractmethod
    def problem(self, node: Node) -> str:
        """Say what is wrong with a command the rule judges.

        Args:
            node: The command.

        Returns:
            What is wrong, or empty when the command is allowed.
        """

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Report each command the rule judges and finds wrong.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        if type(self).subject is _CommandBan.subject:
            outcome.applicable = bool(tree.script.body)
        for node in calls(tree):
            if not self.subject(node):
                continue
            outcome.applicable = True
            detail = self.problem(node)
            if detail:
                outcome.findings.append(Finding(node.line, node.col, detail))
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


class _TreeBan(Rule):
    """A rule found by looking through the whole file.

    A rule found by looking through the whole file. Applicable to any
    file that has a statement.
    """

    @abstractmethod
    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks the rule in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge a file that has at least one statement.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        return Outcome(
            True,
            sorted(
                self.find(tree),
                key=lambda finding: (finding.line, finding.column),
            ),
        )


def _runs(names) -> Callable[[Node], bool]:
    """A subject: commands whose effective command is one of the names.

    A subject: the commands whose effective command is one of the names.

    Args:
        names: The command names.

    Returns:
        A test of one command.
    """
    return lambda node: effective_command(node)[0] in names


class Ban001(_CommandBan):
    """No `eval`."""

    rule_id = "BSH-BAN-001"

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-001 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        return (
            "`eval` runs text as code"
            if effective_command(node)[0] == "eval"
            else ""
        )


class Ban002(_TreeBan):
    """No backtick command substitution.

    Use `$(...)`.
    """

    rule_id = "BSH-BAN-002"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-002 in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """
        return [
            Finding(
                part.line, part.col, "backticks are not allowed; use `$(...)`"
            )
            for part, _ in tree.parts()
            if part.kind == "backtick"
        ]


class Ban003(_CommandBan):
    """No `[ ]` or `test`.

    Use `[[ ]]`.
    """

    rule_id = "BSH-BAN-003"

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-003 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        return (
            "`[ ]` and `test` are not allowed; use `[[ ]]`"
            if effective_command(node)[0] in ("[", "test")
            else ""
        )


class Ban004(_TreeBan):
    """No `function` keyword.

    Use `name() {`.
    """

    rule_id = "BSH-BAN-004"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-004 in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """
        return [
            Finding(
                node.line,
                node.col,
                "the `function` keyword is not allowed; write `name() {`",
            )
            for node in tree.walk()
            if node.kind == "function" and node.keyword_style
        ]


class Ban005(_CommandBan):
    """Use `source`, not `.`.

    The path must be one quoted string: double quotes when it expands,
    else single (QUO-004). Sourced files are never followed.
    """

    rule_id = "BSH-BAN-005"

    def subject(self, node: Node) -> bool:
        """Say whether BSH-BAN-005 judges a command.

        Args:
            node: The statement.

        Returns:
            True when the rule judges the command.
        """
        return _runs(("source", "."))(node)

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-005 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """

        name = command_name(node)
        problem = ""
        if name == ".":
            problem = "write `source`, not `.`"
        elif name == "source" and len(node.words_) >= 2:
            # through a wrapper, or with no path, there is nothing to
            # say: the path rule is about the plain command
            problem = _path_problem(node.words_[1])
        return problem


def _path_problem(path: Word) -> str:
    """What is wrong with the path given to `source`, or empty.

    Args:
        path: The path word.

    Returns:
        The problem, or empty.
    """
    if len(path.parts) != 1:
        return "the path given to `source` must be one quoted string"
    if path.parts[0].kind not in ("dq", "sq"):
        return (
            "the path given to `source` must be a quoted string: "
            "double quotes when it has an expansion, single "
            "quotes when it has none"
        )
    return ""


def _command_finding(node):
    if node.kind != _SIMPLE:
        return None
    if first_word(node) == "let":
        return Finding(
            node.line,
            node.col,
            "`let` is not allowed; use `(( ))` or `$(( ))`",
        )
    if not is_declaration(node) and command_name(node) == "expr":
        return Finding(
            node.line,
            node.col,
            "`expr` is not allowed; use `(( ))` or `$(( ))`",
        )
    return None


class Ban006(_TreeBan):
    """No `expr`, `let` or `$[ ]`.

    Use `$(( ))` or `(( ))`.
    """

    rule_id = "BSH-BAN-006"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-006 in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """
        found = [
            Finding(part.line, part.col, "`$[ ]` is obsolete; use `$(( ))`")
            for part, _ in tree.parts()
            if part.kind == "arith" and part.text.startswith("$[")
        ]
        for node in tree.walk():
            finding = _command_finding(node)
            if finding is not None:
                found.append(finding)
        return found


class Ban007(_TreeBan):
    """No loops over command output split by the shell.

    No loops over command output split by the shell (`for f in $(ls)`).
    Use `while read -r` or `mapfile`.
    """

    rule_id = "BSH-BAN-007"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-007 in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """
        found = []
        for node in tree.walk():
            if node.kind in ("for", "select") and node.items:
                for word in node.items:
                    found += [
                        Finding(
                            part.line,
                            part.col,
                            "the loop runs over command output "
                            "split by the shell; use `mapfile -t` "
                            "or `while IFS= read -r`",
                        )
                        for part in word.parts
                        if part.kind in ("cmdsub", "backtick")
                    ]
        return found


READ_OPTIONS_WITH_A_VALUE = "pnNtudia"


class Ban008(_CommandBan):
    """`read` always has `-r`."""

    rule_id = "BSH-BAN-008"

    def subject(self, node: Node) -> bool:
        """Say whether BSH-BAN-008 judges a command.

        Args:
            node: The statement.

        Returns:
            True when the rule judges the command.
        """
        return _runs(("read",))(node)

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-008 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        # the subject is `read`, so this is a `read` command
        _, args = effective_command(node)
        index = 0
        while index < len(args):
            text = literal(args[index])
            if (
                text is None
                or not text.startswith(_DASH)
                or text in (_DASH, "--")
            ):
                break  # options end at the first word that is not one
            if has_short_option(args[index], "r"):
                return ""
            if text[-1] in READ_OPTIONS_WITH_A_VALUE:
                index += 1  # the option's value
            index += 1
        return "`read` must have `-r`, or a backslash in the input is lost"


class Ban009(_TreeBan):
    """No piping into a shell interpreter.

    Such as `curl ... | bash`.
    """

    rule_id = "BSH-BAN-009"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-009 in the file.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """

        found = []
        for node in tree.walk():
            if node.kind == "pipeline":
                found += _pipes_into_a_shell(node)
        return found


def _pipes_into_a_shell(pipeline: Node) -> list[Finding]:
    """The findings for the later stages of one pipeline.

    Args:
        pipeline: The pipeline.

    Returns:
        The findings.
    """
    found = []
    for stage in pipeline.stages[1:]:
        name = _shell_run_by(stage)
        if name is not None:
            found.append(
                Finding(
                    stage.line,
                    stage.col,
                    f"output is piped into `{name}`, "
                    "which runs it unchecked",
                )
            )
    return found


def _shell_run_by(stage: Node) -> str | None:
    """The shell that a pipeline stage runs, or None.

    Args:
        stage: The pipeline stage.

    Returns:
        The shell's name, or None.
    """
    if stage.kind != _SIMPLE or is_declaration(stage):
        return None
    name = effective_command(stage)[0]
    if name is not None and name.rsplit("/", 1)[-1] in SHELLS:
        return name
    return None


NAMEREF_OPTION = re.compile(r"^-[a-zA-Z]*n[a-zA-Z]*$")
INDIRECT = re.compile(
    r"""
    ^\$\{!
    ([A-Za-z_]\w*|\d+|[@*\#?$!-])    # the name that is read
    (.*)                             # whatever follows the name
    \}$
    """,
    re.VERBOSE | re.S,
)


def _indirect_reads(tree) -> list[Finding]:
    found = []
    for part, _ in tree.parts():
        if part.kind == "param":
            match = INDIRECT.match(part.text)
            if match and not _WHOLE_SUBSCRIPT.match(match.group(2)):
                found.append(
                    Finding(
                        part.line,
                        part.col,
                        "`${!name}` reads a variable by name",
                    )
                )
    return found


def _nameref_options(tree) -> list[Finding]:
    found = []
    for node in tree.walk():
        if node.kind == _SIMPLE and is_declaration(node):
            found += _namerefs_of(node)
    return found


def _namerefs_of(node: Node) -> list[Finding]:
    """The findings for the nameref options of one declaration.

    Args:
        node: The declaration.

    Returns:
        The findings.
    """
    return [
        Finding(
            node.line,
            node.col,
            f"namerefs (`{first_word(node)} {option}`) are not allowed",
        )
        for option in map(literal, node.words_[1:])
        if option is not None and NAMEREF_OPTION.match(option)
    ]


class Ban010(_TreeBan):
    """No indirect expansion and no namerefs.

    No indirect expansion (`${!name}`) and no namerefs (`declare -n`,
    `local -n`). `${!array[@]}` lists indices and `${!prefix*}` lists
    names; `${!name}` and `${!array[0]}` read a variable by name.
    """

    rule_id = "BSH-BAN-010"

    def find(self, tree: Outline) -> list[Finding]:
        """Find what breaks BSH-BAN-010 in the file.

        Report `${!name}` (a variable read by name, not `${!array[@]}`
        or `${!prefix*}`) and the nameref options `-n` of `declare`,
        `local` and `typeset`.

        Args:
            tree: The parsed script.

        Returns:
            The findings.
        """
        return _indirect_reads(tree) + _nameref_options(tree)


class Ban011(_CommandBan):
    """Use `command -v`, not `which`."""

    rule_id = "BSH-BAN-011"

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-011 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        return (
            "`which` is not portable; use `command -v`"
            if effective_command(node)[0] == "which"
            else ""
        )


class Ban012(_CommandBan):
    """`echo` takes no options and only literal text.

    Anything else uses `printf`.
    """

    rule_id = "BSH-BAN-012"

    def subject(self, node: Node) -> bool:
        """Say whether BSH-BAN-012 judges a command.

        Args:
            node: The statement.

        Returns:
            True when the rule judges the command.
        """
        return _runs(("echo",))(node)

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-012 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        for arg in effective_command(node)[1]:
            text = literal(arg)
            if text is None:
                return (
                    "`echo` takes only literal text; use `printf '%s\\n' ...`"
                )
            if text.startswith(_DASH):
                return "`echo` takes no options; use `printf`"
        return ""


class Ban013(_CommandBan):
    """No `sh -c` or `bash -c` with a command string."""

    rule_id = "BSH-BAN-013"

    def subject(self, node: Node) -> bool:
        """Say whether BSH-BAN-013 judges a command.

        Args:
            node: The statement.

        Returns:
            True when the rule judges the command.
        """
        return _runs(SHELLS)(node)

    def problem(self, node: Node) -> str:
        """Say what BSH-BAN-013 finds wrong with a command.

        Args:
            node: The statement.

        Returns:
            What is wrong, or empty when the command is allowed.
        """
        if runs_command_string(effective_command(node)[1]):
            return (
                "a shell is run with a command string; put the "
                "commands in a function"
            )
        return ""


# Shell options whose next word is their value, so that word is not the
# script (BAN-013).
SHELL_OPTIONS_WITH_VALUE = frozenset(
    ["-o", "+o", "-O", "+O", "--rcfile", "--init-file"]
)


def runs_command_string(arguments: list[Word]) -> bool:
    """Say whether `-c` is an option of the shell itself.

    True if `-c` is an option of the shell itself: it comes before the
    first word that is not an option. A word after that (the script, or
    a script held in a variable) and what follows it belong to the
    script.

    Args:
        arguments: The words after the shell's name.

    Returns:
        True if it comes before the first word that is not an option.
    """
    skip_value = False
    for word in arguments:
        if skip_value:
            skip_value = False
            continue
        text = literal(word)
        if not _is_shell_option(text):
            return False
        if has_short_option(word, "c"):
            return True
        skip_value = _takes_value(text)
    return False


def _is_shell_option(text) -> bool:
    return (
        text is not None
        and text not in (_DASH, "--")
        and text[:1] in (_DASH, "+")
    )


def _takes_value(text: str) -> bool:
    """An option such as `-o` whose value is the next word.

    Args:
        text: The option.

    Returns:
        True for such an option.
    """
    return text in SHELL_OPTIONS_WITH_VALUE or (
        text[0] == _DASH and text[1:2] != _DASH and text[-1] in "oO"
    )
