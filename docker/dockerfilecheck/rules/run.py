# python-kind: library
"""RUN: the shell in a RUN stays simple.

See standard section 10, RUN-001 to RUN-009. Anything that is not simple
belongs in a script checked by the Bash checker. A rule here says where;
the text, reason and fix are in rules.json. A finding names the
construct, never the command text.
"""

from __future__ import annotations

__all__ = [
    "Run001",
    "Run002",
    "Run003",
    "Run004",
    "Run005",
    "Run006",
    "Run007",
    "Run008",
    "Run009",
    "at",
]

from itertools import chain

from dockerfilecheck.parser.tree import (
    Dockerfile,
    Instruction,
    ShellCommand,
    Stage,
)
from dockerfilecheck.rules.base import Finding, Outcome, RunRule
from dockerfilecheck.shellfacts import (
    call,
    calls,
    commands,
    has_pipe,
    has_pipefail,
    pipes,
    program,
)
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import effective_shell
from dockerfilecheck.standard import COMMAND_LIMIT, SHELL_NAMES

VERIFIERS = ("sha256sum", "sha512sum")
FETCHERS = ("curl", "wget")
BRANCHES = ("if", "for", "while", "until", "case", "function", "definition")
DEFINITION = "definition"
HEREDOC = "heredoc"


def at(command: ShellCommand, text: str) -> Finding:
    """Make a finding at a command.

    Args:
        command: The command.
        text: What is wrong.

    Returns:
        The finding.
    """
    return Finding(command.line, command.column, text)


class Run001(RunRule):
    """RUN-001: a RUN chains at most five commands."""

    rule_id = "DKF-RUN-001"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-001.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        count = len(commands(instruction))
        if count <= COMMAND_LIMIT:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    instruction.line,
                    instruction.column,
                    f"this RUN chains {count} commands; the limit is "
                    f"{COMMAND_LIMIT}",
                )
            ],
        )


class Run002(RunRule):
    """RUN-002: a RUN has no branch, loop or function definition."""

    rule_id = "DKF-RUN-002"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-002.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = []
        constructs = instruction.shell.constructs if instruction.shell else ()
        for construct in constructs:
            if construct.name in BRANCHES:
                what = f"`{construct.name}`"
                if construct.name == DEFINITION:
                    what = "a function definition"
                found.append(
                    Finding(
                        construct.line,
                        construct.column,
                        f"this RUN has {what}",
                    )
                )
        return Outcome(True, found)


class Run003(RunRule):
    """RUN-003: a RUN has no here-document."""

    rule_id = "DKF-RUN-003"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-003.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        constructs = instruction.shell.constructs if instruction.shell else ()
        found = [
            Finding(item.line, item.column, "this RUN has a here-document")
            for item in constructs
            if item.name == HEREDOC
        ]
        return Outcome(True, found)


class Run004(RunRule):
    """RUN-004: there is no pipe into a shell."""

    rule_id = "DKF-RUN-004"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-004.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = [
            at(right, "a pipe runs its input in a shell")
            for _, right in pipes(instruction)
            if program(right) in SHELL_NAMES
        ]
        return Outcome(has_pipe(instruction), found)


def _named(instruction: Instruction, name: str) -> list[ShellCommand]:
    # The commands of an instruction that run a program.
    return [
        command
        for command in commands(instruction)
        if call(command)[0] == name
    ]


def _uses(instruction: Instruction, name: str, text: str) -> Outcome:
    # An applicable outcome with a finding at each command that runs a
    # program.
    return Outcome(
        True, [at(command, text) for command in _named(instruction, name)]
    )


class Run005(RunRule):
    """RUN-005: there is no `eval`."""

    rule_id = "DKF-RUN-005"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-005.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _uses(instruction, "eval", "this RUN uses eval")


class Run006(RunRule):
    """RUN-006: there is no `sudo`."""

    rule_id = "DKF-RUN-006"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-006.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _uses(instruction, "sudo", "this RUN uses sudo")


class Run007(RunRule):
    """RUN-007: there is no `cd`."""

    rule_id = "DKF-RUN-007"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-007.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _uses(instruction, "cd", "this RUN uses cd; use WORKDIR")


def _verifies(instruction: Instruction) -> bool:
    # Whether the RUN checks a sum or a signature.
    if any(calls(instruction, name) for name in VERIFIERS):
        return True
    return any("--verify" in args for _, args in calls(instruction, "gpg"))


def _fetches(instruction: Instruction) -> list[ShellCommand]:
    # The commands that fetch with curl or wget.
    found = chain.from_iterable(
        calls(instruction, name) for name in FETCHERS
    )
    return [command for command, _ in found]


class Run008(RunRule):
    """RUN-008: a RUN that fetches also verifies."""

    rule_id = "DKF-RUN-008"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-008.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        fetches = _fetches(instruction)
        if not fetches:
            return Outcome()
        if _verifies(instruction):
            return Outcome(True)
        first = min(fetches, key=lambda item: (item.line, item.column))
        return Outcome(
            True, [at(first, "this RUN fetches a file and does not verify it")]
        )


class Run009(RunRule):
    """RUN-009: a pipe comes after a SHELL with `-o pipefail`."""

    rule_id = "DKF-RUN-009"

    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-RUN-009.

        Args:
            instruction: The instruction.
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        pairs = pipes(instruction)
        if not pairs:
            return Outcome()
        shell = effective_shell(dockerfile, stage, instruction)
        if has_pipefail(shell):
            return Outcome(True)
        left = pairs[0][0]
        return Outcome(
            True,
            [
                at(
                    left,
                    "this RUN has a pipe and no SHELL with -o pipefail "
                    "comes before it",
                )
            ],
        )
