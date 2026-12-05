# python-kind: library
"""SEC-001 to SEC-004: secrets are never written into the image.

See standard section 11. A finding names the instruction, the variable
or the fact, and never a value, a URL or a command: the verdict goes to
terminals, CI logs and the model (design section 6). A rule here says
where; the text, reason and fix are in rules.json.
"""

from __future__ import annotations

__all__ = [
    "Sec001",
    "Sec002",
    "Sec003",
    "Sec004",
    "is_secrets_file",
]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    RunRule,
    TreeRule,
)
from dockerfilecheck.rules.copying import copy_sources
from dockerfilecheck.sensitive import (
    has_url_credentials,
    is_secret_path,
    is_sensitive,
)
from dockerfilecheck.shellfacts import call, commands
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import declarations
from dockerfilecheck.standard import (
    SECRET_FILE_NAMES,
    SECRET_FILE_PREFIXES,
    SECRET_FILE_SUFFIXES,
)

ENV = "ENV"
PASSWORD_PROGRAMS = ("chpasswd", "passwd")


def _at_instruction(instruction: Instruction, text: str) -> Finding:
    # A finding at an instruction.
    return Finding(instruction.line, instruction.column, text)


def _secret_declaration(
    instruction: Instruction, name: str, value: str | None
) -> bool:
    # Whether a declaration is reported by SEC-001.
    if not is_sensitive(name):
        return False
    if instruction.name != ENV or value is None:
        return True
    return not is_secret_path(value)


class Sec001(InstructionRule):
    """SEC-001: no ENV or ARG with a sensitive name."""

    rule_id = "DKF-SEC-001"
    keyword = ("ENV", "ARG")
    include_preamble = True

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-SEC-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = [
            _at_instruction(
                instruction,
                f"{instruction.name} {name} has a sensitive name",
            )
            for name, value in declarations(instruction)
            if _secret_declaration(instruction, name, value)
        ]
        return Outcome(True, found)


class Sec002(TreeRule):
    """SEC-002: no credential in a URL."""

    rule_id = "DKF-SEC-002"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-SEC-002.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if not dockerfile.instructions:
            return Outcome()
        return Outcome(
            True,
            [
                _at_instruction(
                    item,
                    f"{item.name} has a URL that carries a user and "
                    "password",
                )
                for item in dockerfile.instructions
                if has_url_credentials(item.args)
            ],
        )


def is_secrets_file(path: str) -> bool:
    """Say whether a path names a secrets file.

    Args:
        path: The path.

    Returns:
        Whether the last part is a secrets file.
    """
    name = path.rstrip("/").rsplit("/", 1)[-1]
    return (
        name in SECRET_FILE_NAMES
        or name.endswith(SECRET_FILE_SUFFIXES)
        or name.startswith(SECRET_FILE_PREFIXES)
    )


class Sec003(InstructionRule):
    """SEC-003: no secrets file is copied in."""

    rule_id = "DKF-SEC-003"
    keyword = ("COPY", "ADD")

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-SEC-003.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if any(flag.name == "from" for flag in instruction.flags):
            return Outcome(True)
        if any(map(is_secrets_file, copy_sources(instruction))):
            return Outcome(
                True,
                [
                    _at_instruction(
                        instruction,
                        f"{instruction.name} copies a secrets file",
                    )
                ],
            )
        return Outcome(True)


class Sec004(RunRule):
    """SEC-004: no password is set."""

    rule_id = "DKF-SEC-004"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-SEC-004.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = [
            Finding(item.line, item.column, "this RUN sets a password")
            for item in commands(instruction)
            if call(item)[0] in PASSWORD_PROGRAMS
        ]
        return Outcome(True, found)
