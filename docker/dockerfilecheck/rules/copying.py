# python-kind: library
"""COPY and LAYER: files come into the image in a way that is clear.

It shows what is copied, and the build cache is used as it is meant to
be (standard sections 8 and 9; COPY-001 to COPY-003, LAYER-001). A rule
here says where; the text, reason and fix are in rules.json.
"""

from __future__ import annotations

__all__ = [
    "Copy001",
    "Copy002",
    "Copy003",
    "DEPENDENCY_INSTALLS",
    "Layer001",
    "URL_SCHEMES",
    "WHOLE_CONTEXT",
    "copies_whole_context",
    "copy_sources",
    "installs_dependencies",
    "is_url",
]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    StageRule,
)
from dockerfilecheck.rules.packages import PIP_VALUE_OPTIONS
from dockerfilecheck.shellfacts import calls, operands
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.standard import ARCHIVE_SUFFIXES

URL_SCHEMES = ("http://", "https://", "ftp://")
WHOLE_CONTEXT = (".", "./")
ADD = "ADD"
COPY = "COPY"
INSTALL = ("install",)


def copy_sources(instruction: Instruction) -> list[str]:
    """Give the source words of a COPY or ADD.

    That is every word but the last (the destination), as a JSON array
    or as written.

    Args:
        instruction: The instruction.

    Returns:
        The sources.
    """
    if instruction.json is not None:
        words = list(instruction.json)
    else:
        words = instruction.args.split()
    return words[:-1]


def is_url(source: str) -> bool:
    """Say whether a source is a URL.

    Args:
        source: The source.

    Returns:
        Whether it is.
    """
    return source.lower().startswith(URL_SCHEMES)


def _at(instruction: Instruction, text: str) -> Finding:
    # A finding at an instruction.
    return Finding(instruction.line, instruction.column, text)


class Copy001(InstructionRule):
    """COPY-001: `ADD` is only for a local archive."""

    rule_id = "DKF-COPY-001"
    keyword = ADD

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-COPY-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        local = [
            word for word in copy_sources(instruction) if not is_url(word)
        ]
        if all(word.lower().endswith(ARCHIVE_SUFFIXES) for word in local):
            return Outcome(True)
        return Outcome(
            True,
            [
                _at(
                    instruction,
                    "ADD is used for something other than a local archive",
                )
            ],
        )


class Copy002(InstructionRule):
    """COPY-002: there is no `ADD` of a URL."""

    rule_id = "DKF-COPY-002"
    keyword = ADD

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-COPY-002.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if any(is_url(word) for word in copy_sources(instruction)):
            return Outcome(True, [_at(instruction, "ADD fetches a URL")])
        return Outcome(True)


def copies_whole_context(instruction: Instruction) -> bool:
    """Say whether a COPY copies the build context itself.

    That is `COPY . dest`, not from another stage.

    Args:
        instruction: The instruction.

    Returns:
        Whether it does.
    """
    if instruction.name != COPY:
        return False
    if any(flag.name == "from" for flag in instruction.flags):
        return False
    return any(word in WHOLE_CONTEXT for word in copy_sources(instruction))


class Copy003(InstructionRule):
    """COPY-003: the final stage does not copy the whole context."""

    rule_id = "DKF-COPY-003"
    keyword = COPY
    final_only = True

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-COPY-003.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if copies_whole_context(instruction):
            return Outcome(
                True,
                [
                    _at(
                        instruction,
                        "the final stage copies the whole build context",
                    )
                ],
            )
        return Outcome(True)


def _names_a_package(word: str) -> bool:
    # Whether an operand of pip is a package, not a path.
    return "/" not in word and not word.startswith(".")


def _pip_install(args: tuple[str, ...]) -> bool:
    # `pip install` with a requirements file or with named packages (a
    # path or `.` is the project itself).
    if args[:1] != INSTALL:
        return False
    if any(arg in ("-r", "--requirement") for arg in args):
        return True
    return any(map(_names_a_package, operands(args[1:], PIP_VALUE_OPTIONS)))


def _pip_installs(instruction: Instruction) -> bool:
    return any(_pip_install(args) for _, args in calls(instruction, "pip"))


def _npm_installs(instruction: Instruction) -> bool:
    return any(
        args[:1] and args[0] in ("install", "i", "ci")
        for _, args in calls(instruction, "npm")
    )


def _yarn_or_bundle_installs(instruction: Instruction) -> bool:
    found = calls(instruction, "yarn") + calls(instruction, "bundle")
    return any(args[:1] == INSTALL for _, args in found)


def _go_downloads(instruction: Instruction) -> bool:
    return any(
        args[:2] == ("mod", "download")
        for _, args in calls(instruction, "go")
    )


def _cargo_fetches(instruction: Instruction) -> bool:
    return any(
        args[:1] == ("fetch",) for _, args in calls(instruction, "cargo")
    )


def _maven_goal(args: tuple[str, ...]) -> bool:
    return any(arg.startswith("dependency:") for arg in args)


def _maven_resolves(instruction: Instruction) -> bool:
    return any(_maven_goal(args) for _, args in calls(instruction, "mvn"))


DEPENDENCY_INSTALLS = (
    _pip_installs,
    _npm_installs,
    _yarn_or_bundle_installs,
    _go_downloads,
    _cargo_fetches,
    _maven_resolves,
)


def installs_dependencies(instruction: Instruction) -> bool:
    """Say whether a `RUN` installs the dependencies of the project.

    Not the project itself: pip with a requirements file or named
    packages, npm or yarn install or ci, go mod download, bundle
    install, cargo fetch, or a Maven dependency goal.

    Args:
        instruction: The instruction.

    Returns:
        Whether it does.
    """
    if instruction.name != "RUN":
        return False
    return any(check(instruction) for check in DEPENDENCY_INSTALLS)


class Layer001(StageRule):
    """LAYER-001: dependencies are installed before the whole copy."""

    rule_id = "DKF-LAYER-001"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-LAYER-001.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        whole = None
        installed_first = False
        found = []
        for instruction in stage.instructions:
            if whole is None and copies_whole_context(instruction):
                whole = instruction
            elif installs_dependencies(instruction):
                if whole is None:
                    installed_first = True
                elif not installed_first:
                    found.append(
                        _at(
                            whole,
                            "the whole build context is copied before "
                            "dependencies are installed",
                        )
                    )
                    break
        return Outcome(whole is not None or installed_first, found)
