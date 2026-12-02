"""BASE: every build starts from an image that is the same today and next month (standard section 3; BASE-001 to BASE-004).
A rule here says where; the text, reason and fix are in rules.json."""
from typing import Callable, Optional, Tuple

from ..images import Reference, is_pinned, parse, resolve, variables
from ..parser.tree import Dockerfile, Stage
from ..sources import SourceFile
from ..stages import base_stage, global_args
from .base import Finding, Outcome, StageRule


def judged_reference(stage: Stage, dockerfile: Dockerfile) -> Optional[Reference]:
    """The reference a BASE rule judges for a stage: the base image with the ARG defaults put in. None when it is exempt
    (`scratch`, or an earlier stage) or when a variable has no default (BASE-004 reports that)."""
    if stage.base.lower() == "scratch" or base_stage(dockerfile, stage) is not None:
        return None
    text, complete = resolve(stage.base, global_args(dockerfile))
    return parse(text) if complete else None


def where(stage: Stage) -> Tuple[int, int]:
    instruction = stage.from_instruction
    return instruction.args_line, instruction.args_column


def judge(stage: Stage, dockerfile: Dockerfile, problem: Callable[[Reference], Optional[str]]) -> Outcome:
    """Judge the reference of a stage with one rule's `problem` (None when the reference is fine)."""
    reference = judged_reference(stage, dockerfile)
    if reference is None:
        return Outcome()
    text = problem(reference)
    if text is None:
        return Outcome(True)
    line, column = where(stage)
    return Outcome(True, [Finding(line, column, f"the base image of stage {stage.index + 1} {text}")])


class Base001(StageRule):
    rule_id = "DKF-BASE-001"

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        return judge(stage, dockerfile, lambda ref: None if ref.tag or ref.digest else "has no tag or digest")


class Base002(StageRule):
    rule_id = "DKF-BASE-002"

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        return judge(stage, dockerfile, lambda ref: "uses the tag latest" if ref.tag == "latest" else None)


def _unversioned(reference: Reference) -> Optional[str]:
    # No tag is BASE-001's and `latest` is BASE-002's; this rule judges a tag that names a release.
    if reference.tag is None or reference.tag == "latest" or is_pinned(reference):
        return None
    return "has a tag with no version of at least major.minor, and no digest"


class Base003(StageRule):
    rule_id = "DKF-BASE-003"

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        return judge(stage, dockerfile, _unversioned)


class Base004(StageRule):
    rule_id = "DKF-BASE-004"

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        defaults = global_args(dockerfile)
        used = variables(stage.base)
        if not used:
            return Outcome()
        line, column = where(stage)
        found = [Finding(line, column, f"the base image of stage {stage.index + 1} uses ${{{name}}}, which has no default")
                 for name, has_fallback in used if defaults.get(name) is None and not has_fallback]
        return Outcome(True, found)
