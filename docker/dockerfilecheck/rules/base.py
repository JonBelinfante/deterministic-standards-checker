"""What a rule is (design sections 4.2 and 4.9).

A rule is a class with an ID and one hook. The base class owns `check`, so a rule cannot override it, and the guards live
in the base, so a rule author cannot forget them. A rule says where one file breaks it. It never reads files, sees other
rules, or knows the reason or fix: those come from dockerfilecheck/data/rules.json (PRD F10). The target guard (decision 006)
is the orchestrator's, because only it holds the catalogue.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from ..parser.tree import Dockerfile, Instruction, Stage
from ..shellfacts import shell_kind
from ..sources import SourceFile
from ..stages import effective_shell


@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule."""

    line: int  # 1-based
    column: int  # 1-based
    detail: str  # what is wrong here, in plain words; names, never quotes, a value


@dataclass
class Outcome:
    """What a rule found in one file. applicable is False when the file has nothing for the rule to check; the rule
    then gives no finding and cannot fail the file (design 4.7)."""

    applicable: bool = False
    findings: List[Finding] = field(default_factory=list)


class Rule:
    """Base class for rules that read the bytes. Set `id` to the full ID and write `check_source`."""

    id = ""

    def check(self, source: SourceFile) -> Outcome:
        return self.check_source(source)

    def check_source(self, source: SourceFile) -> Outcome:
        raise NotImplementedError

    @property
    def short_id(self) -> str:
        return self.id.replace("DKF-", "", 1)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.id}>"


class TreeRule(Rule):
    """A rule that reads the parsed file. Write `check_tree`. Not applicable to a file that does not parse."""

    def check(self, source: SourceFile) -> Outcome:
        if source.tree is None:
            return Outcome()
        return self.check_tree(source.tree, source)

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        raise NotImplementedError


class StageRule(TreeRule):
    """A rule that judges each stage on its own. Write `check_stage` and return `Outcome(True, findings)`, or `Outcome()`
    when the stage has nothing for the rule. With `final_only` it judges the final stage alone. Applicable when any
    stage was judged."""

    final_only = False

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        stages = dockerfile.stages[-1:] if self.final_only else dockerfile.stages
        outcomes = [self.check_stage(stage, dockerfile, source) for stage in stages]
        return Outcome(any(o.applicable for o in outcomes), [f for o in outcomes for f in o.findings])

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        raise NotImplementedError


class InstructionRule(StageRule):
    """A rule that judges each instruction of one keyword (`keyword = "RUN"`, or a tuple of keywords). Write
    `check_instruction` and return `Outcome(True, findings)`. Applicable when the file has at least one such instruction
    in scope. With `include_preamble` the instructions before the first `FROM` are judged too, with no stage."""

    keyword = ""
    include_preamble = False

    def _wanted(self, instruction: Instruction) -> bool:
        keywords = (self.keyword,) if isinstance(self.keyword, str) else self.keyword
        return instruction.name in keywords

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        outcome = super().check_tree(dockerfile, source)
        if not self.include_preamble:
            return outcome
        before = [self.check_instruction(i, None, dockerfile, source) for i in dockerfile.preamble if self._wanted(i)]
        return Outcome(outcome.applicable or any(o.applicable for o in before),
                       [f for o in before for f in o.findings] + outcome.findings)

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        outcomes = [self.check_instruction(i, stage, dockerfile, source) for i in stage.instructions if self._wanted(i)]
        return Outcome(any(o.applicable for o in outcomes), [f for o in outcomes for f in o.findings])

    def check_instruction(self, instruction: Instruction, stage: Optional[Stage], dockerfile: Dockerfile,
                          source: SourceFile) -> Outcome:
        raise NotImplementedError


class RunRule(InstructionRule):
    """A rule about the shell in a `RUN`. Write `check_run`. A `RUN` is judged only when its effective shell is `/bin/sh`
    or bash (decision 005); under another shell it is not applicable."""

    keyword = "RUN"

    def check_instruction(self, instruction: Instruction, stage: Optional[Stage], dockerfile: Dockerfile,
                          source: SourceFile) -> Outcome:
        if stage is None or shell_kind(effective_shell(dockerfile, stage, instruction)) == "other":
            return Outcome()
        return self.check_run(instruction, stage, dockerfile, source)

    def check_run(self, instruction: Instruction, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        raise NotImplementedError
