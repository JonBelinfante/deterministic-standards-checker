# python-kind: library
"""CMD: the container starts its process directly and can be stopped.

See standard section 6, CMD-001 to CMD-003.
"""

from __future__ import annotations

__all__ = ["Cmd001", "Cmd002", "Cmd003"]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    StageRule,
)
from dockerfilecheck.shellfacts import SHELL_PROGRAMS
from dockerfilecheck.sources import SourceFile

START = ("CMD", "ENTRYPOINT")
EXEC = "exec"


class Cmd001(InstructionRule):
    """CMD-001: CMD and ENTRYPOINT use exec form."""

    rule_id = "DKF-CMD-001"
    keyword = START

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-CMD-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if instruction.form == EXEC:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    instruction.line,
                    instruction.column,
                    f"{instruction.name} is in shell form",
                )
            ],
        )


def _starts_a_shell(words: tuple[str, ...]) -> bool:
    # Whether an exec form is `sh -c` or `bash -c`.
    if len(words) <= 1:
        return False
    return words[0].rsplit("/", 1)[-1] in SHELL_PROGRAMS and words[1] == "-c"


class Cmd002(InstructionRule):
    """CMD-002: the exec form does not start with a shell and -c."""

    rule_id = "DKF-CMD-002"
    keyword = START

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-CMD-002.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        words = instruction.json
        if words is None:
            return Outcome()
        if not _starts_a_shell(words):
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    instruction.line,
                    instruction.column,
                    f"{instruction.name} starts with a shell and -c",
                )
            ],
        )


class Cmd003(StageRule):
    """CMD-003: a stage has at most one CMD and one ENTRYPOINT."""

    rule_id = "DKF-CMD-003"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-CMD-003.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = []
        applicable = False
        for name in START:
            same = [
                instruction
                for instruction in stage.instructions
                if instruction.name == name
            ]
            applicable = applicable or bool(same)
            found += [
                Finding(
                    extra.line,
                    extra.column,
                    f"stage {stage.index + 1} has more than one {name}; "
                    "only the last counts",
                )
                for extra in same[1:]
            ]
        return Outcome(applicable, found)
