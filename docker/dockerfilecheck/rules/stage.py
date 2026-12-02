# python-kind: library
"""STAGE: multi-stage builds name their stages once.

They copy from what exists (standard section 4; STAGE-001, STAGE-002).
"""

from __future__ import annotations

__all__ = ["Stage001", "Stage002"]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    TreeRule,
    override,
)
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import copy_source

NO_FLAG = "none"
UNKNOWN = "unknown"


class Stage001(TreeRule):
    """STAGE-001: stage names are unique."""

    rule_id = "DKF-STAGE-001"

    @override
    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        named = [
            stage for stage in dockerfile.stages if stage.name is not None
        ]
        if not named:
            return Outcome()
        seen: dict[str, int] = {}
        found = []
        for stage in named:
            earlier = seen.get(stage.name)
            if earlier is not None:
                instruction = stage.from_instruction
                found.append(
                    Finding(
                        instruction.line,
                        instruction.column,
                        f"stage {stage.index + 1} reuses the name "
                        f"`{stage.name}` of stage {earlier + 1}",
                    )
                )
            else:
                seen[stage.name] = stage.index
        return Outcome(True, found)


class Stage002(InstructionRule):
    """STAGE-002: `COPY --from` names something that exists."""

    rule_id = "DKF-STAGE-002"
    keyword = "COPY"

    @override
    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        kind, _ = copy_source(dockerfile, stage, instruction)
        if kind == NO_FLAG:
            return Outcome()
        if kind != UNKNOWN:
            return Outcome(True)
        flag = next(flag for flag in instruction.flags if flag.name == "from")
        return Outcome(
            True,
            [
                Finding(
                    flag.line,
                    flag.column,
                    "COPY --from names no earlier stage and is not an "
                    "image reference",
                )
            ],
        )
