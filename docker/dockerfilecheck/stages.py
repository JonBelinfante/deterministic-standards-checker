"""Facts about stages (design 4.4): names, bases, the final stage, ARGs, WORKDIR, the effective SHELL, COPY --from."""
from typing import Dict, List, Optional, Tuple

from .parser.words import split_words
from .parser.tree import Dockerfile, Instruction, Stage

DEFAULT_SHELL = ("/bin/sh", "-c")


def declarations(instruction: Instruction) -> List[Tuple[str, Optional[str]]]:
    """The (name, value) pairs of an `ENV`, `ARG` or `LABEL`; the value is None when none is given. `ENV` and `LABEL` take
    `KEY=value` words, or the legacy `KEY value` (the first word has no `=`: the rest is its value)."""
    words = split_words(instruction.args)
    if instruction.name != "ARG" and words and "=" not in words[0]:
        return [(words[0], " ".join(words[1:]) if len(words) > 1 else None)]
    pairs = []
    for word in words:
        name, equals, value = word.partition("=")
        pairs.append((name, value if equals else None))
    return pairs


def is_legacy_form(instruction: Instruction) -> bool:
    """An `ENV` or `LABEL` written `KEY value`, not `KEY=value`."""
    words = split_words(instruction.args)
    return bool(words) and "=" not in words[0]


def global_args(dockerfile: Dockerfile) -> Dict[str, Optional[str]]:
    """The ARGs declared before the first FROM, with their defaults (None when there is none). Later ones win."""
    found: Dict[str, Optional[str]] = {}
    for instruction in dockerfile.preamble:
        if instruction.name == "ARG":
            found.update(declarations(instruction))
    return found


def stage_args(stage: Stage) -> Dict[str, Optional[str]]:
    """The ARGs a stage declares for itself."""
    found: Dict[str, Optional[str]] = {}
    for instruction in stage.instructions:
        if instruction.name == "ARG":
            found.update(declarations(instruction))
    return found


def base_stage(dockerfile: Dockerfile, stage: Stage) -> Optional[Stage]:
    """The earlier stage this stage is built from (`FROM build`), or None when it starts from an image."""
    for earlier in dockerfile.stages[: stage.index]:
        if earlier.name is not None and earlier.name == stage.base.lower():
            return earlier
    return None


def lineage(dockerfile: Dockerfile, stage: Stage) -> List[Stage]:
    """The stage, then the stage it is built from, and so on."""
    chain = [stage]
    parent = base_stage(dockerfile, stage)
    while parent is not None:
        chain.append(parent)
        parent = base_stage(dockerfile, parent)
    return chain


def _from_flag(instruction: Instruction) -> Optional[str]:
    return next((flag.value for flag in instruction.flags if flag.name == "from"), None)


def _earlier_stage_named(dockerfile: Dockerfile, stage: Stage, value: str) -> Optional[Stage]:
    return next((earlier for earlier in dockerfile.stages[: stage.index]
                 if earlier.name is not None and earlier.name == value.lower()), None)


def copy_source(dockerfile: Dockerfile, stage: Stage, instruction: Instruction) -> Tuple[str, Optional[Stage]]:
    """What `COPY --from=X` names: ("none", None) without the flag; ("stage", the earlier stage) for a name or a number of an
    earlier stage; ("image", None) for a reference holding `/` or `:`; ("unknown", None) otherwise."""
    value = _from_flag(instruction)
    if value is None:
        return "none", None
    earlier = _earlier_stage_named(dockerfile, stage, value)
    if earlier is not None:
        return "stage", earlier
    if value.isdigit() and int(value) < stage.index:
        return "stage", dockerfile.stages[int(value)]
    if "/" in value or ":" in value:
        return "image", None
    return "unknown", None


def workdir_set_before(dockerfile: Dockerfile, stage: Stage, instruction: Instruction) -> bool:
    """A WORKDIR comes before the instruction in its stage, or anywhere in a stage it is built from."""
    position = next(n for n, member in enumerate(stage.instructions) if member is instruction)
    if any(earlier.name == "WORKDIR" for earlier in stage.instructions[:position]):
        return True
    parent = base_stage(dockerfile, stage)
    return parent is not None and any(i.name == "WORKDIR" for s in lineage(dockerfile, parent) for i in s.instructions)


def effective_shell(dockerfile: Dockerfile, stage: Stage, instruction: Instruction) -> Tuple[str, ...]:
    """The words of the last SHELL before the instruction in its stage, or in the stages it is built from; /bin/sh -c by default."""
    chain = lineage(dockerfile, stage)
    for member in chain:
        last = None
        for earlier in member.instructions:
            if member is stage and earlier is instruction:
                break
            if earlier.name == "SHELL" and earlier.json is not None:
                last = earlier.json
        if last is not None:
            return last
    return DEFAULT_SHELL
