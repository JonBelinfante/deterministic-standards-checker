# python-kind: library
"""BASE: every build starts from an image that does not change.

The image is the same today and next month (standard section 3;
BASE-001 to BASE-004). A rule here says where; the text, reason and fix
are in rules.json.
"""

from __future__ import annotations

__all__ = ["Base001", "Base002", "Base003", "Base004"]

from collections.abc import Callable

from dockerfilecheck.images import (
    Reference,
    is_pinned,
    parse,
    resolve,
    variables,
)
from dockerfilecheck.parser.tree import Dockerfile, Stage
from dockerfilecheck.rules.base import (
    Finding,
    Outcome,
    StageRule,
)
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import base_stage, global_args

SCRATCH = "scratch"
LATEST = "latest"
BASE_OF_STAGE = "the base image of stage"


def judged_reference(
    stage: Stage, dockerfile: Dockerfile
) -> Reference | None:
    """Give the reference a BASE rule judges for a stage.

    Args:
        stage: The stage.
        dockerfile: The parsed file.

    Returns:
        The base image with the ARG defaults put in. None when it is
        exempt (`scratch`, or an earlier stage) or when a variable has
        no default (BASE-004 reports that).
    """
    if stage.base.lower() == SCRATCH:
        return None
    if base_stage(dockerfile, stage) is not None:
        return None
    text, complete = resolve(stage.base, global_args(dockerfile))
    return parse(text) if complete else None


def where(stage: Stage) -> tuple[int, int]:
    """Give the place of the reference of a stage.

    Args:
        stage: The stage.

    Returns:
        The line and the column.
    """
    instruction = stage.from_instruction
    return instruction.args_line, instruction.args_column


def judge(
    stage: Stage,
    dockerfile: Dockerfile,
    problem: Callable[[Reference], str | None],
) -> Outcome:
    """Judge the reference of a stage with the `problem` of one rule.

    Args:
        stage: The stage.
        dockerfile: The parsed file.
        problem: Says what is wrong with a reference, or None when the
            reference is fine.

    Returns:
        What the rule found.
    """
    reference = judged_reference(stage, dockerfile)
    if reference is None:
        return Outcome()
    text = problem(reference)
    if text is None:
        return Outcome(True)
    line, column = where(stage)
    return Outcome(
        True,
        [Finding(line, column, f"{BASE_OF_STAGE} {stage.index + 1} {text}")],
    )


def untagged(reference: Reference) -> str | None:
    """Say whether a reference has no tag and no digest.

    Args:
        reference: The reference.

    Returns:
        What is wrong, or None.
    """
    if reference.tag or reference.digest:
        return None
    return "has no tag or digest"


def latest(reference: Reference) -> str | None:
    """Say whether a reference uses the tag `latest`.

    Args:
        reference: The reference.

    Returns:
        What is wrong, or None.
    """
    return "uses the tag latest" if reference.tag == LATEST else None


def unversioned(reference: Reference) -> str | None:
    """Say whether a reference has a tag that names no release.

    No tag is BASE-001's and `latest` is BASE-002's. This rule judges a
    tag that names a release.

    Args:
        reference: The reference.

    Returns:
        What is wrong, or None.
    """
    if (
        reference.tag is None
        or reference.tag == LATEST
        or is_pinned(reference)
    ):
        return None
    return (
        "has a tag with no version of at least major.minor, "
        "and no digest"
    )


class Base001(StageRule):
    """BASE-001: the base image has a tag or a digest."""

    rule_id = "DKF-BASE-001"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-BASE-001.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return judge(stage, dockerfile, untagged)


class Base002(StageRule):
    """BASE-002: the base image does not use the tag `latest`."""

    rule_id = "DKF-BASE-002"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-BASE-002.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return judge(stage, dockerfile, latest)


class Base003(StageRule):
    """BASE-003: the tag of the base image names a release."""

    rule_id = "DKF-BASE-003"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-BASE-003.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return judge(stage, dockerfile, unversioned)


class Base004(StageRule):
    """BASE-004: a variable in the base image has a default."""

    rule_id = "DKF-BASE-004"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-BASE-004.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        defaults = global_args(dockerfile)
        used = variables(stage.base)
        if not used:
            return Outcome()
        line, column = where(stage)
        found = [
            Finding(
                line,
                column,
                f"{BASE_OF_STAGE} {stage.index + 1} uses ${{{name}}}, "
                "which has no default",
            )
            for name, has_fallback in used
            if defaults.get(name) is None and not has_fallback
        ]
        return Outcome(True, found)
