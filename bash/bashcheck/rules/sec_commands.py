# python-kind: library
"""SEC: privileges, secrets and redirections (SEC-003 to SEC-008)."""
from __future__ import annotations

__all__ = [
    "OCTAL_WRITABLE",
    "SYMBOLIC_CLAUSE",
    "Sec003",
    "Sec004",
    "Sec005",
    "Sec006",
    "Sec007",
    "Sec008",
]

import re
from typing import Iterable

from bashcheck.commands import calls, command_chain, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import CommandRule, Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import expansions, param_name
from bashcheck.tables import secret_like


_PERMISSIONS_GROUP = 3

OCTAL_WRITABLE = re.compile(r"^[0-7]{0,1}[0-7]{3}$")

SYMBOLIC_CLAUSE = re.compile(r"^([ugoa]*)([-+=])([rwxXst]*)$")


def _operands(args: list[Word]) -> list[Word]:
    """Arguments that are not options (everything after `--` counts).

    Args:
        args: The arguments of the command.

    Returns:
        The operands.
    """
    out, ended = [], False
    for arg in args:
        text = literal(arg)
        if not ended and text == "--":
            ended = True
        elif ended or text is None or not text.startswith("-"):
            out.append(arg)
    return out


def _world_writable(mode: str) -> bool:
    """Whether a file mode lets everyone write.

    Args:
        mode: The mode, octal or symbolic.

    Returns:
        True for a world-writable mode.
    """
    if OCTAL_WRITABLE.match(mode):
        return int(mode[-1]) & 2 != 0
    for clause in mode.split(","):
        match = SYMBOLIC_CLAUSE.match(clause)
        if (
            match
            and match.group(2) in "+="
            and "w" in match.group(_PERMISSIONS_GROUP)
            and set(match.group(1)) & {"o", "a"}
        ):
            return True
    return False


class Sec003(TreeRule):
    """No world-writable modes in `chmod`."""

    rule_id = "BSH-SEC-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "chmod":
                continue
            operands = _operands(args)
            if not operands:
                continue
            outcome.applicable = True
            mode = literal(operands[0])
            if mode is not None and _world_writable(mode):
                outcome.findings.append(
                    Finding(
                        operands[0].line,
                        operands[0].col,
                        f"mode `{mode}` lets every user write",
                    )
                )
        return outcome


class Sec004(TreeRule):
    """No `sudo`, `su` or `doas`."""

    rule_id = "BSH-SEC-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            outcome.applicable = True
            banned = [
                word
                for word in command_chain(node)
                if word in ("sudo", "su", "doas")
            ]
            if banned:
                outcome.findings.append(
                    Finding(
                        node.line, node.col, f"`{banned[0]}` raises privileges"
                    )
                )
        return outcome


class Sec005(CommandRule):
    """A secret-like variable is not an argument to an external command.

    See definition 18.
    """

    # every external command is in scope: `commands` is empty
    rule_id = "BSH-SEC-005"

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-SEC-005.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        for word in args:
            for part in expansions(word):
                variable = param_name(part)
                if (
                    variable
                    and secret_like(variable)
                    and not part.text.startswith("${#")
                ):  # `${#x}` is a length
                    yield Finding(
                        part.line,
                        part.col,
                        f"`{variable}` is passed to `{name}` as an "
                        "argument, where `ps` shows it",
                    )


class Sec006(TreeRule):
    """The format (first argument) of `printf` is a string literal."""

    rule_id = "BSH-SEC-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "printf":
                continue
            rest, index = list(args), 0
            while index < len(rest) and literal(rest[index]) in ("-v", "--"):
                index += 2 if literal(rest[index]) == "-v" else 1
            if index >= len(rest):
                continue
            outcome.applicable = True
            if rest[index].static_value() is None:
                outcome.findings.append(
                    Finding(
                        rest[index].line,
                        rest[index].col,
                        "the `printf` format is not a string literal",
                    )
                )
        return outcome


class Sec007(CommandRule):
    """`ssh` and `scp` do not turn off host-key checking."""

    rule_id = "BSH-SEC-007"
    commands = ("ssh", "scp")
    external = False
    UNSAFE = ("stricthostkeychecking=no", "userknownhostsfile=/dev/null")

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-SEC-007.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        for word in args:
            text = (
                (word.static_value() or word.text)
                .lower()
                .replace('"', "")
                .replace("'", "")
            )
            if any(bad in text for bad in self.UNSAFE):
                yield Finding(
                    word.line,
                    word.col,
                    f"`{name}` is told not to check the host key",
                )


def _secrets_written(node) -> list[Finding]:
    """Each secret-like variable written to a file by a command.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    found = []
    for word in node.words_[1:]:
        for part in expansions(word):
            name = param_name(part)
            if name and secret_like(name) and not part.text.startswith("${#"):
                found.append(
                    Finding(
                        part.line,
                        part.col,
                        f"`{name}` is written to a file before `umask 077`",
                    )
                )
    return found


class Sec008(TreeRule):
    """A secret is not written to a file without `umask 077`.

    A `umask 077`, or a stricter one, must come earlier in the script.
    """

    rule_id = "BSH-SEC-008"
    MASK = re.compile(r"^0?[0-7]77$")

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-008.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        restricted = self._restricted_lines(tree)
        for node in calls(tree):
            if not any(
                redirect.op in (">", ">>", ">|")
                and (redirect.fd in (None, "", "1"))
                for redirect in node.redirs
            ):
                continue
            outcome.applicable = True
            if not any(line < node.line for line in restricted):
                outcome.findings += _secrets_written(node)
        return outcome

    def _restricted_lines(self, tree: Outline) -> list[int]:
        """The lines of each `umask` that is 077 or stricter.

        Args:
            tree: The parsed file.

        Returns:
            The line numbers.
        """
        return [
            node.line
            for node in calls(tree)
            if effective_command(node)[0] == "umask"
            and any(
                self.MASK.match(literal(arg) or "")
                for arg in effective_command(node)[1]
            )
        ]
