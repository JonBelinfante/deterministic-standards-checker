# python-kind: library
"""Facts about stages (design 4.4).

Names, bases, the final stage, ARGs, WORKDIR, the effective SHELL and
COPY --from.
"""

from __future__ import annotations

__all__ = [
    "DEFAULT_SHELL",
    "base_stage",
    "copy_source",
    "declarations",
    "effective_shell",
    "global_args",
    "is_legacy_form",
    "lineage",
    "stage_args",
    "workdir_set_before",
]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.parser.words import split_words

DEFAULT_SHELL = ("/bin/sh", "-c")
ARG = "ARG"
WORKDIR = "WORKDIR"
SHELL = "SHELL"
EQUALS = "="
FROM_FLAG = "from"
NONE = "none"
STAGE = "stage"
IMAGE = "image"
UNKNOWN = "unknown"


def declarations(instruction: Instruction) -> list[tuple[str, str | None]]:
    """Read the names and values of an `ENV`, `ARG` or `LABEL`.

    The value is None when none is given. `ENV` and `LABEL` take
    `KEY=value` words, or the legacy `KEY value` (the first word has no
    `=`: the rest is its value).

    Args:
        instruction: The instruction.

    Returns:
        The name and the value of each declaration.
    """
    words = split_words(instruction.args)
    if instruction.name != ARG and words and EQUALS not in words[0]:
        rest = " ".join(words[1:]) if len(words) > 1 else None
        return [(words[0], rest)]
    pairs = []
    for word in words:
        name, equals, value = word.partition(EQUALS)
        pairs.append((name, value if equals else None))
    return pairs


def is_legacy_form(instruction: Instruction) -> bool:
    """Say whether an `ENV` or `LABEL` is written `KEY value`.

    Args:
        instruction: The instruction.

    Returns:
        Whether it is written `KEY value`, not `KEY=value`.
    """
    words = split_words(instruction.args)
    return bool(words) and EQUALS not in words[0]


def arg_defaults(
    instructions: tuple[Instruction, ...],
) -> dict[str, str | None]:
    """Collect the ARGs of a list of instructions.

    Args:
        instructions: The instructions.

    Returns:
        The default of each ARG, which is None when there is none.
        Later ones win.
    """
    found: dict[str, str | None] = {}
    for instruction in instructions:
        if instruction.name == ARG:
            found.update(declarations(instruction))
    return found


def global_args(dockerfile: Dockerfile) -> dict[str, str | None]:
    """Collect the ARGs declared before the first FROM.

    Args:
        dockerfile: The parsed file.

    Returns:
        The default of each ARG, which is None when there is none.
        Later ones win.
    """
    return arg_defaults(dockerfile.preamble)


def stage_args(stage: Stage) -> dict[str, str | None]:
    """Collect the ARGs a stage declares for itself.

    Args:
        stage: The stage.

    Returns:
        The default of each ARG, which is None when there is none.
    """
    return arg_defaults(stage.instructions)


def base_stage(dockerfile: Dockerfile, stage: Stage) -> Stage | None:
    """Find the earlier stage this stage is built from (`FROM build`).

    Args:
        dockerfile: The parsed file.
        stage: The stage.

    Returns:
        The earlier stage, or None when it starts from an image.
    """
    for earlier in dockerfile.stages[: stage.index]:
        if earlier.name is not None and earlier.name == stage.base.lower():
            return earlier
    return None


def lineage(dockerfile: Dockerfile, stage: Stage) -> list[Stage]:
    """Follow the stages a stage is built from.

    Args:
        dockerfile: The parsed file.
        stage: The stage.

    Returns:
        The stage, then the stage it is built from, and so on.
    """
    chain = [stage]
    parent = base_stage(dockerfile, stage)
    while parent is not None:
        chain.append(parent)
        parent = base_stage(dockerfile, parent)
    return chain


def from_flag(instruction: Instruction) -> str | None:
    """Find the value of the `--from` flag.

    Args:
        instruction: The instruction.

    Returns:
        The value, or None.
    """
    return next(
        (
            flag.value
            for flag in instruction.flags
            if flag.name == FROM_FLAG
        ),
        None,
    )


def earlier_stage_named(
    dockerfile: Dockerfile, stage: Stage, value: str
) -> Stage | None:
    """Find an earlier stage by its name.

    Args:
        dockerfile: The parsed file.
        stage: The stage.
        value: The name, in any letter case.

    Returns:
        The earlier stage, or None.
    """
    return next(
        (
            earlier
            for earlier in dockerfile.stages[: stage.index]
            if earlier.name is not None and earlier.name == value.lower()
        ),
        None,
    )


def copy_source(
    dockerfile: Dockerfile, stage: Stage, instruction: Instruction
) -> tuple[str, Stage | None]:
    """Say what `COPY --from=X` names.

    Args:
        dockerfile: The parsed file.
        stage: The stage of the instruction.
        instruction: The COPY instruction.

    Returns:
        "none" and None without the flag. "stage" and the earlier stage
        for a name or a number of an earlier stage. "image" and None for
        a reference holding `/` or `:`. "unknown" and None otherwise.
    """
    value = from_flag(instruction)
    if value is None:
        return NONE, None
    kind: str = UNKNOWN
    found = None
    earlier = earlier_stage_named(dockerfile, stage, value)
    if earlier is not None:
        kind, found = STAGE, earlier
    elif value.isdigit() and int(value) < stage.index:
        kind, found = STAGE, dockerfile.stages[int(value)]
    elif "/" in value or ":" in value:
        kind = IMAGE
    return kind, found


def has_workdir(stages: list[Stage]) -> bool:
    """Say whether any of the stages has a WORKDIR.

    Args:
        stages: The stages.

    Returns:
        Whether any of them has a WORKDIR.
    """
    return any(
        any(member.name == WORKDIR for member in stage.instructions)
        for stage in stages
    )


def workdir_set_before(
    dockerfile: Dockerfile, stage: Stage, instruction: Instruction
) -> bool:
    """Say whether a WORKDIR comes before an instruction.

    It is in the stage of the instruction, or anywhere in a stage that
    one is built from.

    Args:
        dockerfile: The parsed file.
        stage: The stage of the instruction.
        instruction: The instruction.

    Returns:
        Whether a WORKDIR comes before it.
    """
    position = next(
        number
        for number, member in enumerate(stage.instructions)
        if member is instruction
    )
    if any(
        earlier.name == WORKDIR for earlier in stage.instructions[:position]
    ):
        return True
    parent = base_stage(dockerfile, stage)
    return parent is not None and has_workdir(lineage(dockerfile, parent))


def last_shell(
    member: Stage, stage: Stage, instruction: Instruction
) -> tuple[str, ...] | None:
    """Find the last SHELL in a stage before an instruction.

    Args:
        member: The stage to look in.
        stage: The stage of the instruction.
        instruction: The instruction.

    Returns:
        The words of the last SHELL, or None.
    """
    last = None
    for earlier in member.instructions:
        if member is stage and earlier is instruction:
            break
        if earlier.name == SHELL and earlier.json is not None:
            last = earlier.json
    return last


def effective_shell(
    dockerfile: Dockerfile, stage: Stage, instruction: Instruction
) -> tuple[str, ...]:
    """Find the shell that runs an instruction.

    Args:
        dockerfile: The parsed file.
        stage: The stage of the instruction.
        instruction: The instruction.

    Returns:
        The words of the last SHELL before the instruction in its stage,
        or in the stages it is built from. By default /bin/sh -c.
    """
    for member in lineage(dockerfile, stage):
        last = last_shell(member, stage, instruction)
        if last is not None:
            return last
    return DEFAULT_SHELL
