# python-kind: library
"""SEC-006: nothing turns off verification in a RUN or an ENV.

That is the verification of a certificate, a signature or a host key
(standard section 11). A finding names the variable, the program or the
switch. A rule here says where; the text, reason and fix are in
rules.json.
"""

from __future__ import annotations

__all__ = [
    "ENVIRONMENT",
    "PROGRAM_SWITCHES",
    "SWITCHES",
    "Sec006",
    "environment_switch",
    "is_short_cluster_with_k",
    "switched_off",
]

from dockerfilecheck.parser.tree import (
    Dockerfile,
    Instruction,
    ShellCommand,
    Stage,
)
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
)
from dockerfilecheck.shellfacts import call, commands
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import declarations

ENV = "ENV"
OFF = "0"
CURL = "curl"
NPM_SETTING = "strict-ssl"
# The longest cluster of short options that is read as curl's.
LONGEST_CLUSTER = 7
# What switches verification off: the program, the words among its
# arguments, and what it is called.
SWITCHES = (
    (CURL, ("--insecure",), "curl --insecure"),
    ("wget", ("--no-check-certificate",), "wget --no-check-certificate"),
    ("pip", ("--trusted-host",), "pip --trusted-host"),
    (
        "apt-get",
        ("--allow-unauthenticated",),
        "apt-get --allow-unauthenticated",
    ),
)
ENVIRONMENT = (
    ("GIT_SSL_NO_VERIFY", None),
    ("NODE_TLS_REJECT_UNAUTHORIZED", OFF),
    ("PYTHONHTTPSVERIFY", OFF),
)


def is_short_cluster_with_k(argument: str) -> bool:
    """Say whether an argument is curl's `-k`, alone or in a cluster.

    A cluster such as `-sk` or `-fsSLk` counts. `--insecure` and other
    long options do not.

    Args:
        argument: The argument.

    Returns:
        Whether it is.
    """
    if not argument.startswith("-") or argument.startswith("--"):
        return False
    letters = argument[1:]
    short = letters.isalpha() and len(argument) <= LONGEST_CLUSTER
    return short and "k" in letters


def _matches(argument: str, words: tuple[str, ...]) -> bool:
    # Whether an argument is one of the words, alone or with `=value`.
    return any(
        argument == word or argument.startswith(word + "=") for word in words
    )


def _long_switch(program: str, arguments: tuple[str, ...]) -> str:
    for name, words, what in SWITCHES:
        if program == name and any(
            _matches(argument, words) for argument in arguments
        ):
            return what
    return ""


def _curl_k(arguments: tuple[str, ...], lowered: list[str]) -> str:
    found = any(map(is_short_cluster_with_k, arguments))
    return "curl -k" if found else ""


def _git_no_verify(arguments: tuple[str, ...], lowered: list[str]) -> str:
    off = "http.sslverify=false" in lowered
    return "git http.sslVerify=false" if off else ""


def _npm_no_strict_ssl(
    arguments: tuple[str, ...], lowered: list[str]
) -> str:
    spaced = any(
        lowered[index] == NPM_SETTING and lowered[index + 1] == "false"
        for index in range(len(lowered) - 1)
    )
    if "strict-ssl=false" in lowered or spaced:
        return "npm strict-ssl false"
    return ""


def _ssh_no_host_check(
    arguments: tuple[str, ...], lowered: list[str]
) -> str:
    off = any("stricthostkeychecking=no" in word for word in lowered)
    return "ssh StrictHostKeyChecking=no" if off else ""


# The programs with a switch of their own besides SWITCHES: the program
# and its check of the arguments and the lowered arguments.
PROGRAM_SWITCHES = {
    CURL: _curl_k,
    "git": _git_no_verify,
    "npm": _npm_no_strict_ssl,
    "ssh": _ssh_no_host_check,
}


def switched_off(program: str, arguments: tuple[str, ...]) -> str:
    """Name the switch among the arguments that turns verification off.

    Args:
        program: The program.
        arguments: Its arguments.

    Returns:
        What it is called, or "" when there is none.
    """
    what = _long_switch(program, arguments)
    if what:
        return what
    check = PROGRAM_SWITCHES.get(program)
    if check is None:
        return ""
    return check(arguments, [word.lower() for word in arguments])


def environment_switch(name: str, value: str | None) -> str:
    """Name the environment variable that turns verification off.

    Args:
        name: The name of the variable.
        value: Its value, or None.

    Returns:
        The name, or "" when the variable does not turn it off.
    """
    for wanted, needed in ENVIRONMENT:
        if name == wanted and (needed is None or value == needed):
            return name
    return ""


def _assignment_findings(command: ShellCommand) -> list[Finding]:
    # A finding for each variable on the command that switches
    # verification off.
    found = []
    for word in command.words:
        name, equals, value = word.partition("=")
        if equals and environment_switch(name, value):
            found.append(
                Finding(
                    command.line,
                    command.column,
                    f"{name} switches verification off",
                )
            )
    return found


def _command_findings(command: ShellCommand) -> list[Finding]:
    # A variable that switches verification off set on the command, then
    # a switch among its arguments.
    found = _assignment_findings(command)
    program, arguments = call(command)
    what = switched_off(program, arguments)
    if what:
        found.append(
            Finding(
                command.line,
                command.column,
                f"{what} switches verification off",
            )
        )
    return found


class Sec006(InstructionRule):
    """SEC-006: verification is not turned off."""

    rule_id = "DKF-SEC-006"
    keyword = ("RUN", ENV)

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-SEC-006.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if instruction.name == ENV:
            found = [
                Finding(
                    instruction.line,
                    instruction.column,
                    f"ENV {name} switches verification off",
                )
                for name, value in declarations(instruction)
                if environment_switch(name, value)
            ]
            return Outcome(True, found)
        found = []
        for command in commands(instruction):
            found += _command_findings(command)
        return Outcome(True, found)
