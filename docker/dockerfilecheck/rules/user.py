"""USER: the container does not run as root (standard section 5; USER-001, USER-002). Both judge the final stage."""
from ..parser.tree import Stage
from ..sources import SourceFile
from .base import Finding, Outcome, StageRule

ROOT_NAMES = ("root", "0")


class User001(StageRule):
    rule_id = "DKF-USER-001"
    final_only = True

    def check_stage(self, stage: Stage, dockerfile, source: SourceFile) -> Outcome:
        if any(instruction.name == "USER" for instruction in stage.instructions):
            return Outcome(True)
        instruction = stage.from_instruction
        return Outcome(True, [Finding(instruction.line, instruction.column, "the final stage has no USER instruction")])


class User002(StageRule):
    rule_id = "DKF-USER-002"
    final_only = True

    def check_stage(self, stage: Stage, dockerfile, source: SourceFile) -> Outcome:
        users = [instruction for instruction in stage.instructions if instruction.name == "USER"]
        if not users:
            return Outcome()
        last = users[-1]
        if last.args.split(":", 1)[0].strip().lower() in ROOT_NAMES:
            return Outcome(True, [Finding(last.line, last.column, "the last USER of the final stage is root")])
        return Outcome(True)
