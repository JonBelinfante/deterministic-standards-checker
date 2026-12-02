"""CMD: the container starts its process directly and can be stopped (standard section 6; CMD-001 to CMD-003)."""
from ..parser.tree import Stage
from ..shellfacts import SHELL_PROGRAMS
from ..sources import SourceFile
from .base import Finding, InstructionRule, Outcome, StageRule

START = ("CMD", "ENTRYPOINT")


class Cmd001(InstructionRule):
    rule_id = "DKF-CMD-001"
    keyword = START

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if instruction.form == "exec":
            return Outcome(True)
        return Outcome(True, [Finding(instruction.line, instruction.column, f"{instruction.name} is in shell form")])


class Cmd002(InstructionRule):
    rule_id = "DKF-CMD-002"
    keyword = START

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        words = instruction.json
        if words is None:
            return Outcome()
        wrapped = len(words) > 1 and words[0].rsplit("/", 1)[-1] in SHELL_PROGRAMS and words[1] == "-c"
        if not wrapped:
            return Outcome(True)
        return Outcome(True, [Finding(instruction.line, instruction.column, f"{instruction.name} starts with a shell and -c")])


class Cmd003(StageRule):
    rule_id = "DKF-CMD-003"

    def check_stage(self, stage: Stage, dockerfile, source: SourceFile) -> Outcome:
        found = []
        applicable = False
        for name in START:
            same = [instruction for instruction in stage.instructions if instruction.name == name]
            applicable = applicable or bool(same)
            for extra in same[1:]:
                found.append(Finding(extra.line, extra.column, f"stage {stage.index + 1} has more than one {name}; only the last counts"))
        return Outcome(applicable, found)
