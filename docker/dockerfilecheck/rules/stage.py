"""STAGE: multi-stage builds name their stages once and copy from what exists (standard section 4; STAGE-001, STAGE-002)."""
from ..sources import SourceFile
from ..stages import copy_source
from .base import Finding, InstructionRule, Outcome, TreeRule


class Stage001(TreeRule):
    rule_id = "DKF-STAGE-001"

    def check_tree(self, dockerfile, source: SourceFile) -> Outcome:
        named = [stage for stage in dockerfile.stages if stage.name is not None]
        if not named:
            return Outcome()
        seen = {}
        found = []
        for stage in named:
            if stage.name in seen:
                instruction = stage.from_instruction
                found.append(Finding(instruction.line, instruction.column,
                                     f"stage {stage.index + 1} reuses the name `{stage.name}` of stage {seen[stage.name] + 1}"))
            else:
                seen[stage.name] = stage.index
        return Outcome(True, found)


class Stage002(InstructionRule):
    rule_id = "DKF-STAGE-002"
    keyword = "COPY"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        kind, _ = copy_source(dockerfile, stage, instruction)
        if kind == "none":
            return Outcome()
        if kind != "unknown":
            return Outcome(True)
        flag = next(flag for flag in instruction.flags if flag.name == "from")
        return Outcome(True, [Finding(flag.line, flag.column, "COPY --from names no earlier stage and is not an image reference")])
