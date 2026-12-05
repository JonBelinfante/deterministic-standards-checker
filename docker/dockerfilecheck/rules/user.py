# python-kind: library
"""USER: the container does not run as root.

See standard section 5, USER-001 and USER-002. Both judge the final
stage.
"""

from __future__ import annotations

__all__ = ["User001", "User002"]

from dockerfilecheck.parser.tree import Dockerfile, Stage
from dockerfilecheck.rules.base import (
    Finding,
    Outcome,
    StageRule,
)
from dockerfilecheck.sources import SourceFile

ROOT_NAMES = ("root", "0")
USER = "USER"


class User001(StageRule):
    """USER-001: the final stage has a USER."""

    rule_id = "DKF-USER-001"
    final_only = True

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-USER-001.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if any(
            instruction.name == USER for instruction in stage.instructions
        ):
            return Outcome(True)
        instruction = stage.from_instruction
        return Outcome(
            True,
            [
                Finding(
                    instruction.line,
                    instruction.column,
                    "the final stage has no USER instruction",
                )
            ],
        )


class User002(StageRule):
    """USER-002: the last USER of the final stage is not root."""

    rule_id = "DKF-USER-002"
    final_only = True

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-USER-002.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        users = [
            instruction
            for instruction in stage.instructions
            if instruction.name == USER
        ]
        if not users:
            return Outcome()
        last = users[-1]
        if last.args.split(":", 1)[0].strip().lower() in ROOT_NAMES:
            return Outcome(
                True,
                [
                    Finding(
                        last.line,
                        last.column,
                        "the last USER of the final stage is root",
                    )
                ],
            )
        return Outcome(True)
