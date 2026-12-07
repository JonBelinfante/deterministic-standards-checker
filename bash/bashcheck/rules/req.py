# python-kind: library
"""REQ: the list of required commands (REQ-001 to REQ-004)."""
from __future__ import annotations

__all__ = ["NAME", "Req001", "Req002", "Req003", "Req004", "used_names"]

import re

from bashcheck.blocks import functions
from bashcheck.commands import calls, command_name, effective_command, literal
from bashcheck.config import Thresholds
from bashcheck.externals import external_commands
from bashcheck.header import header_of
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile
from bashcheck.statements import after_locals, function_body

NAME = re.compile(r"^[A-Za-z0-9._+\-]+$")


def _problem(words: list[str]):
    """What is wrong with the words of a `# Requires:` line.

    Args:
        words: The words of the command.

    Returns:
        The reason, or None.
    """
    problem = None
    if not words:
        problem = (
            "the `# Requires:` line is empty; write `none` if nothing "
            "is needed"
        )
    elif words == ["none"]:
        problem = None
    elif "none" in words or not all(NAME.match(word) for word in words):
        problem = (
            "`# Requires:` is command names separated by spaces, or `none`"
        )
    elif words != sorted(set(words)):
        problem = (
            "the commands in `# Requires:` are not in alphabetical "
            "order, without repeats"
        )
    return problem


class Req001(Rule):
    """The header has a `# Requires:` line in the standard form.

    It lists commands, space-separated, in alphabetical order, or
    `none`.
    """

    rule_id = "BSH-REQ-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-REQ-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        field = header_of(source).field("Requires")
        if field is None:
            return Outcome(
                True, [Finding(1, 1, "the header has no `# Requires:` line")]
            )
        problem = _problem(field.value.split())
        return Outcome(
            True,
            [Finding(field.line, 1, problem)] if problem is not None else [],
        )


def used_names(tree: Outline) -> set[str]:
    """The commands the script uses.

    Args:
        tree: The parsed file.

    Returns:
        The commands it runs, plus the names it hands to `find -exec`
        and `xargs` (listing those is allowed).
    """
    names = {name for _, name, _ in external_commands(tree)}
    for node in calls(tree):
        name, args = effective_command(node)
        texts = [literal(arg) for arg in args]
        if name == "find":
            names |= _exec_names(texts)
        elif name == "xargs":
            names |= _xargs_names(texts)
    return names


def _exec_names(texts: list[str]) -> set[str]:
    """The commands named after `-exec`, `-execdir`, `-ok` or `-okdir`.

    Args:
        texts: The argument texts.

    Returns:
        The names.
    """
    return {
        texts[index + 1]
        for index, text in enumerate(texts)
        if text in ("-exec", "-execdir", "-ok", "-okdir")
        and index + 1 < len(texts)
        and texts[index + 1]
    }


def _xargs_names(texts: list[str]) -> set[str]:
    """The command `xargs` runs: its first word that is not an option.

    Args:
        texts: The argument texts.

    Returns:
        A set holding the name, or empty.
    """
    rest = [
        text for text in texts if text is not None and not text.startswith("-")
    ]
    return set(rest[:1])


class Req002(Rule):
    """Every external command the script runs is listed (see 17)."""

    rule_id = "BSH-REQ-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-REQ-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        listed = header_of(source).requires
        if tree is None or listed is None:
            return Outcome()
        outcome = Outcome(True)
        seen: set[str] = set()
        for node, name, _ in external_commands(tree):
            if name not in listed and name not in seen:
                seen.add(name)
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{name}` is run but not listed in `# Requires:`",
                    )
                )
        return outcome


class Req003(Rule):
    """Every listed command is used (definition 17).

    Names given to `-exec` and `xargs` count as used.
    """

    rule_id = "BSH-REQ-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-REQ-003.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        field = header_of(source).field("Requires")
        if tree is None or field is None:
            return Outcome()
        used = used_names(tree)
        findings = [
            Finding(
                field.line,
                1,
                f"`{name}` is listed in `# Requires:` but never run",
            )
            for name in (header_of(source).requires or [])
            if name not in used
        ]
        return Outcome(True, findings)


def _after_loop(statements: list[Node]) -> list[Node]:
    """The statements after the argument loop.

    Args:
        statements: The statements in order.

    Returns:
        The statements, or none when `main` has no loop.
    """
    loop = next(
        (
            index
            for index, statement in enumerate(statements)
            if statement.kind in ("while", "until")
        ),
        None,
    )
    return statements[loop + 1 :] if loop is not None else []


def _first_after_checks(after: list[Node]):
    """The first statement that is not an argument check.

    An argument check is an and-or list, or `check_environment`.

    Args:
        after: The statements after the loop.

    Returns:
        The statement, or None.
    """
    index = 0
    while index < len(after) and (
        after[index].kind == "andor"
        or _calls(after[index], "check_environment")
    ):
        index += 1
    return after[index] if index < len(after) else None


def _calls_with_list(first, listed) -> bool:
    """Whether a statement calls `require_commands` with the list.

    Args:
        first: The statement.
        listed: The commands listed.

    Returns:
        True if the list is exactly the `# Requires:` list.
    """
    if (
        first is None
        or not _calls(first, "require_commands")
        or listed is None
    ):
        return False
    return [word.static_value() for word in first.words_[1:]] == listed


def _missing_list_call(
    statements: list[Node], first: Node | None, main: Node
) -> Finding:
    """Report a `require_commands` call that is not in place.

    Args:
        statements: The statements of `main`.
        first: The first statement after the checks, or None.
        main: The `main` function.

    Returns:
        The finding.
    """
    where = (
        first
        or next(
            (
                statement
                for statement in statements
                if _calls(statement, "require_commands")
            ),
            None,
        )
        or main
    )
    return Finding(
        where.line,
        where.col,
        "`main` does not call `require_commands` with "
        "the `# Requires:` list straight after the "
        "argument loop",
    )


class Req004(Rule):
    """`main` calls `require_commands` with the `Requires:` list.

    The call comes straight after the argument loop.
    """

    rule_id = "BSH-REQ-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the call to `require_commands`.

        After the argument loop, the only statements before the call are
        the check of the positional arguments (an and-or list) and the
        call to `check_environment`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        main = functions(source).get("main")
        if main is None:
            return Outcome()
        statements = after_locals(function_body(main))
        first = _first_after_checks(_after_loop(statements))
        if _calls_with_list(first, header_of(source).requires):
            return Outcome(True)
        return Outcome(True, [_missing_list_call(statements, first, main)])


def _calls(node, name: str) -> bool:
    return node.kind == "simple" and command_name(node) == name
