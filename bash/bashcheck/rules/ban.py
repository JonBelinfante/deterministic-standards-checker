# python-kind: library
"""BAN: constructs the standard does not allow (BAN-001 to BAN-007)."""
from __future__ import annotations

__all__ = [
    "Ban001",
    "Ban002",
    "Ban003",
    "Ban004",
    "Ban005",
    "Ban006",
    "Ban007",
]

from bashcheck.commands import (
    command_name,
    effective_command,
    first_word,
    is_declaration,
)
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.ban_shared import _SIMPLE, _CommandBan, _TreeBan, _runs
from bashcheck.rules.base import Finding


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
