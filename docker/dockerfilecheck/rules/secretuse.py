# python-kind: library
"""SEC-005: no literal secret on a command line.

See standard section 11. A finding names the variable, the header or the
program, and never a value. A rule here says where; the text, reason and
fix are in rules.json.
"""

from __future__ import annotations

__all__ = ["Sec005", "literal_secret_word", "mysql_literal_password"]

from dockerfilecheck.parser.tree import (
    Dockerfile,
    Instruction,
    ShellCommand,
    Stage,
)
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
)
from dockerfilecheck.sensitive import is_literal, is_sensitive
from dockerfilecheck.shellfacts import call, commands
from dockerfilecheck.sources import SourceFile

COMMAND_INSTRUCTIONS = ("RUN", "CMD", "ENTRYPOINT", "HEALTHCHECK")
HEADERS = ("authorization:", "x-api-key:", "x-auth-token:")
MYSQL_PROGRAMS = ("mysql", "mysqladmin", "mysqldump")
NAME_EXTRAS = "_-."
ATTACHED_OPTION = "-p"


def _literal_assignment(word: str) -> str:
    # `NAME=value` or `--name=value` with a sensitive name and a literal
    # value.
    name, equals, value = word.lstrip("-").partition("=")
    if (
        equals
        and all(char.isalnum() or char in NAME_EXTRAS for char in name)
        and is_sensitive(name.replace("-", "_"))
        and is_literal(value)
    ):
        return f"{name} is set to a literal value on a command line"
    return ""


def _literal_header(word: str) -> str:
    # A header with a literal token, such as `Authorization: Bearer
    # abc`.
    lowered = word.lower()
    for header in HEADERS:
        if lowered.startswith(header):
            token = word[len(header):].split()
            if token and is_literal(token[-1]):
                name = word[:len(header) - 1]
                return f"the {name} header carries a literal token"
    return ""


def literal_secret_word(word: str) -> str:
    """Describe what is wrong with a command word.

    It reports a `NAME=value` or `--name=value` with a sensitive name
    and a literal value, or a literal token in a header.

    Args:
        word: The word.

    Returns:
        The description, or "" when nothing is wrong.
    """
    return _literal_assignment(word) or _literal_header(word)


def _attached_password(argument: str) -> bool:
    # Whether an argument is `-p` with a literal password attached.
    start = len(ATTACHED_OPTION)
    return (
        argument.startswith(ATTACHED_OPTION)
        and len(argument) > start
        and not argument.startswith("--")
        and is_literal(argument[start:])
    )


def mysql_literal_password(
    program: str, arguments: tuple[str, ...]
) -> bool:
    """Say whether a mysql program is given `-pPASSWORD`.

    The password is attached to the option.

    Args:
        program: The program.
        arguments: Its arguments.

    Returns:
        Whether it is.
    """
    return program in MYSQL_PROGRAMS and any(
        map(_attached_password, arguments)
    )


def _command_findings(command: ShellCommand) -> list[Finding]:
    # The findings of SEC-005 for one command.
    found = [
        Finding(command.line, command.column, problem)
        for problem in map(literal_secret_word, command.words)
        if problem
    ]
    program, arguments = call(command)
    if mysql_literal_password(program, arguments):
        found.append(
            Finding(
                command.line,
                command.column,
                f"{program} -p carries a literal password",
            )
        )
    return found


class Sec005(InstructionRule):
    """SEC-005: no literal secret on a command line."""

    rule_id = "DKF-SEC-005"
    keyword = COMMAND_INSTRUCTIONS

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-SEC-005.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = []
        for command in commands(instruction):
            found += _command_findings(command)
        return Outcome(True, found)
