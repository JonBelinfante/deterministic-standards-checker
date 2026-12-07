# python-kind: library
"""PKG: packages are installed small, repeatable and cached correctly.

See standard section 7, PKG-001 to PKG-007. Each rule is applicable when
a `RUN` runs the tool it is about. A rule here says where; the text,
reason and fix are in rules.json.
"""

from __future__ import annotations

__all__ = [
    "GO_VALUE_OPTIONS",
    "NPM_VALUE_OPTIONS",
    "PIP_VALUE_OPTIONS",
    "Pkg001",
    "Pkg002",
    "Pkg003",
    "Pkg004",
    "Pkg005",
    "Pkg006",
    "Pkg007",
    "apt_installs",
]

from dockerfilecheck.parser.tree import (
    Dockerfile,
    Instruction,
    ShellCommand,
    Stage,
)
from dockerfilecheck.rules.base import Finding, Outcome, RunRule
from dockerfilecheck.shellfacts import calls, operands
from dockerfilecheck.sources import SourceFile

LISTS = "/var/lib/apt/lists"
APT = "apt-get"
INSTALL = "install"
CI = "ci"
# Options of `pip install` and `go install` that take the next word as
# their value, so it is not a package.
PIP_VALUE_OPTIONS = (
    "-r",
    "--requirement",
    "-c",
    "--constraint",
    "-e",
    "--editable",
    "-i",
    "--index-url",
    "--extra-index-url",
    "-f",
    "--find-links",
    "-t",
    "--target",
    "--prefix",
    "--root",
    "--cache-dir",
    "--trusted-host",
    "--platform",
    "--python-version",
    "--implementation",
    "--abi",
    "--progress-bar",
    "--src",
)
NPM_VALUE_OPTIONS = (
    "--prefix",
    "--registry",
    "--workspace",
    "-w",
    "--loglevel",
    "--userconfig",
    "--cache",
)
GO_VALUE_OPTIONS = (
    "-tags",
    "-ldflags",
    "-gcflags",
    "-asmflags",
    "-gccgoflags",
    "-mod",
    "-modfile",
    "-overlay",
    "-p",
    "-pkgdir",
    "-C",
    "-installsuffix",
    "-buildmode",
    "-compiler",
    "-toolexec",
    "-pgo",
)
UNPINNED_GO_VERSIONS = ("latest", "upgrade", "patch")


def _at(command: ShellCommand, text: str) -> Finding:
    # A finding at a command.
    return Finding(command.line, command.column, text)


def apt_installs(
    instruction: Instruction,
) -> list[tuple[ShellCommand, tuple[str, ...]]]:
    """Find the `apt-get install` commands of an instruction.

    Args:
        instruction: The instruction.

    Returns:
        Each command with its arguments.
    """
    return [
        (command, args)
        for command, args in calls(instruction, APT)
        if INSTALL in args
    ]


class Pkg001(RunRule):
    """PKG-001: `apt-get install` uses `--no-install-recommends`."""

    rule_id = "DKF-PKG-001"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-001.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        installs = apt_installs(instruction)
        return Outcome(
            bool(installs),
            [
                _at(command, "apt-get install has no --no-install-recommends")
                for command, args in installs
                if "--no-install-recommends" not in args
            ],
        )


def _removes_lists(instruction: Instruction) -> bool:
    # Whether an `rm` removes the lists of apt.
    return any(
        any(word.startswith(LISTS) for word in args)
        for _, args in calls(instruction, "rm")
    )


class Pkg002(RunRule):
    """PKG-002: `apt-get install` removes the lists in the same RUN."""

    rule_id = "DKF-PKG-002"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-002.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        installs = apt_installs(instruction)
        if not installs:
            return Outcome()
        if _removes_lists(instruction):
            return Outcome(True)
        return Outcome(
            True,
            [
                _at(
                    installs[0][0],
                    "this RUN runs apt-get install and does not remove "
                    f"{LISTS}",
                )
            ],
        )


class Pkg003(RunRule):
    """PKG-003: `apt-get update` is with the install that follows."""

    rule_id = "DKF-PKG-003"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-003.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        updates = [
            command
            for command, args in calls(instruction, APT)
            if "update" in args
        ]
        if not updates:
            return Outcome()
        if apt_installs(instruction):
            return Outcome(True)
        return Outcome(
            True,
            [
                _at(
                    updates[0],
                    "apt-get update is not in the same RUN as an apt-get "
                    "install",
                )
            ],
        )


def _unpinned(word: str) -> bool:
    # Whether a word names a package that is not pinned.
    return "/" not in word and not word.startswith(".") and "==" not in word


class Pkg004(RunRule):
    """PKG-004: `pip install` pins a named package with `==`."""

    rule_id = "DKF-PKG-004"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-004.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        installs = [
            (command, args)
            for command, args in calls(instruction, "pip")
            if args[:1] == (INSTALL,)
        ]
        found = [
            _at(command, "pip install names a package that is not pinned "
               "with ==")
            for command, args in installs
            if any(map(_unpinned, operands(args[1:], PIP_VALUE_OPTIONS)))
        ]
        return Outcome(bool(installs), found)


def _installs_a_project(args: tuple[str, ...]) -> bool:
    # Whether an npm call is an install of the project, not `ci`.
    return args[0] != CI and not operands(args[1:], NPM_VALUE_OPTIONS)


class Pkg005(RunRule):
    """PKG-005: the packages of a project use `npm ci`."""

    rule_id = "DKF-PKG-005"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-005.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        npm = [
            (command, args)
            for command, args in calls(instruction, "npm")
            if args[:1] and args[0] in (INSTALL, "i", CI)
        ]
        found = [
            _at(command, "npm install is used, not npm ci")
            for command, args in npm
            if _installs_a_project(args)
        ]
        return Outcome(bool(npm), found)


class Pkg006(RunRule):
    """PKG-006: `apk add` uses `--no-cache`."""

    rule_id = "DKF-PKG-006"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-006.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        adds = [
            (command, args)
            for command, args in calls(instruction, "apk")
            if "add" in args
        ]
        return Outcome(
            bool(adds),
            [
                _at(command, "apk add has no --no-cache")
                for command, args in adds
                if "--no-cache" not in args
            ],
        )


def _go_problem(
    command: ShellCommand, args: tuple[str, ...]
) -> Finding | None:
    # `go get`, or a `go install` of a module with no version or with
    # `latest`. A path is the project itself.
    if args[0] == "get":
        return _at(command, "go get is used in a build")
    for word in operands(args[1:], GO_VALUE_OPTIONS):
        if word.startswith((".", "/")):
            continue
        version = word.partition("@")[2]
        if not version or version in UNPINNED_GO_VERSIONS:
            return _at(command, "go install names no version, or latest")
    return None


class Pkg007(RunRule):
    """PKG-007: `go install` names a version, and no `go get`."""

    rule_id = "DKF-PKG-007"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-PKG-007.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        judged = [
            (command, args)
            for command, args in calls(instruction, "go")
            if args[:1] in ((INSTALL,), ("get",))
        ]
        problems = [_go_problem(command, args) for command, args in judged]
        found = [problem for problem in problems if problem is not None]
        return Outcome(bool(judged), found)
