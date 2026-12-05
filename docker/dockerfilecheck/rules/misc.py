# python-kind: library
"""HLTH, LABEL, ENV, MODE and MISC: the smaller families.

Health checks, label keys, environment and arguments, file modes, the
working directory and ports (standard sections 12 to 16). A rule here
says where; the text, reason and fix are in rules.json.
"""

from __future__ import annotations

__all__ = [
    "Env001",
    "Env002",
    "Hlth001",
    "Label001",
    "Misc001",
    "Misc002",
    "Misc003",
    "Mode001",
    "names_admin_port",
    "world_writable",
]

from dockerfilecheck.images import variables
from dockerfilecheck.names import dns_label_problem
from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.parser.words import split_words
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    StageRule,
    TreeRule,
    merge,
)
from dockerfilecheck.shellfacts import call, commands
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import (
    declarations,
    global_args,
    is_legacy_form,
    workdir_set_before,
)
from dockerfilecheck.standard import ADMIN_PORTS

CMD = "CMD"
SLASH = "/"
DASH = "-"
# A path that starts with one of these is absolute or unknown.
ABSOLUTE_OR_VARIABLE = (SLASH, "$")
COPY = "COPY"
ADD = "ADD"
OCTAL_DIGITS = "01234567"
# The bit that gives write to others in one octal digit.
WRITE_BIT = 2
# The fewest dot-separated parts of a reverse-DNS label key.
LABEL_PARTS = 3
ALWAYS_PASS_ENDINGS = ("|| true", "|| exit 0")
ALWAYS_PASS_WORDS = (("true",), ("exit", "0"))


def _at(instruction: Instruction, text: str) -> Finding:
    # A finding at an instruction.
    return Finding(instruction.line, instruction.column, text)


def _always_passes(instruction: Instruction) -> bool:
    # Whether the command of a HEALTHCHECK is made to always pass.
    if instruction.json is not None:
        last = instruction.json[-1].strip() if instruction.json else ""
        return last.endswith(ALWAYS_PASS_ENDINGS)
    seen = commands(instruction)
    if not seen or seen[-1].separator != "||":
        return False
    return seen[-1].words in ALWAYS_PASS_WORDS


class Hlth001(InstructionRule):
    """HLTH-001: a HEALTHCHECK does not always pass."""

    rule_id = "DKF-HLTH-001"
    keyword = "HEALTHCHECK"

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-HLTH-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if instruction.subcommand != CMD:
            return Outcome()
        if _always_passes(instruction):
            return Outcome(
                True,
                [
                    _at(
                        instruction,
                        "this HEALTHCHECK ends in a command that makes it "
                        "always pass",
                    )
                ],
            )
        return Outcome(True)


def _bad_label_key(key: str) -> bool:
    # Whether a key is not a reverse-DNS name of at least three parts.
    parts = key.split(".")
    if len(parts) < LABEL_PARTS:
        return True
    return any(map(dns_label_problem, parts))


class Label001(InstructionRule):
    """LABEL-001: a label key is a reverse-DNS name."""

    rule_id = "DKF-LABEL-001"
    keyword = "LABEL"

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-LABEL-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = [
            _at(
                instruction,
                f"the label key `{key}` is not a reverse-DNS name of at "
                "least three parts",
            )
            for key, _ in declarations(instruction)
            if "$" not in key and _bad_label_key(key)
        ]
        return Outcome(True, found)


class Env001(InstructionRule):
    """ENV-001: ENV uses `KEY=value`."""

    rule_id = "DKF-ENV-001"
    keyword = "ENV"

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-ENV-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if is_legacy_form(instruction):
            return Outcome(
                True,
                [_at(instruction, "ENV is written KEY value, not KEY=value")],
            )
        return Outcome(True)


def _undeclared_uses(
    instruction: Instruction,
    globals_: dict[str, str | None],
    known: set[str],
    reported: set[str],
) -> list[str]:
    # The global ARG names an instruction uses that the stage has not
    # declared and that are not yet reported.
    names = [name for name, _ in variables(instruction.args)]
    wanted = set(globals_) - known - reported
    return list(dict.fromkeys(name for name in names if name in wanted))


class Env002(StageRule):
    """ENV-002: a global ARG used in a stage is declared again."""

    rule_id = "DKF-ENV-002"

    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage against DKF-ENV-002.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        globals_ = global_args(dockerfile)
        if not globals_:
            return Outcome()
        known: set[str] = set()
        reported: set[str] = set()
        found = []
        for instruction in stage.instructions:
            if instruction.name in ("ARG", "ENV"):
                known.update(name for name, _ in declarations(instruction))
            for name in _undeclared_uses(
                instruction, globals_, known, reported
            ):
                reported.add(name)
                found.append(
                    _at(
                        instruction,
                        f"{instruction.name} uses ${{{name}}}, a global ARG "
                        f"that stage {stage.index + 1} does not declare",
                    )
                )
        return Outcome(True, found)


def world_writable(mode: str) -> bool:
    """Say whether a mode makes a file world-writable.

    It is a numeric mode whose last digit has the write bit, or a
    symbolic one that adds write for `o` or `a`.

    Args:
        mode: The mode.

    Returns:
        Whether it does.
    """
    if mode.isdigit():
        octal = all(char in OCTAL_DIGITS for char in mode)
        return octal and int(mode[-1]) & WRITE_BIT != 0
    return any(map(_adds_write_for_others, mode.split(",")))


def _adds_write_for_others(clause: str) -> bool:
    # A symbolic clause such as `o+w` or `a=rw` that gives write to
    # others or to all.
    position = next(
        (index for index, char in enumerate(clause) if char in "+-="), -1
    )
    if position < 0 or clause[position] == DASH:
        return False
    who, permissions = clause[:position], clause[position + 1:]
    return "w" in permissions and ("o" in who or "a" in who)


def _writable_flag(flag_value: str | None) -> bool:
    # Whether the value of a `--chmod` flag is world-writable.
    return flag_value is not None and world_writable(flag_value)


def _flag_findings(instruction: Instruction) -> Outcome:
    # Applicable when a `--chmod` flag is present, with a finding for
    # each that is world-writable.
    flags = [flag for flag in instruction.flags if flag.name == "chmod"]
    found = [
        Finding(
            flag.line,
            flag.column,
            f"{instruction.name} --chmod makes a file world-writable",
        )
        for flag in flags
        if _writable_flag(flag.value)
    ]
    return Outcome(bool(flags), found)


def _chmod_findings(instruction: Instruction) -> Outcome:
    # Applicable when a `chmod` command is present, with a finding for
    # each whose mode is world-writable.
    found = []
    judged = False
    for command in commands(instruction):
        program, arguments = call(command)
        if program == "chmod":
            judged = True
            modes = [word for word in arguments if not word.startswith(DASH)]
            if modes and world_writable(modes[0]):
                found.append(
                    Finding(
                        command.line,
                        command.column,
                        "chmod makes a file world-writable",
                    )
                )
    return Outcome(judged, found)


class Mode001(TreeRule):
    """MODE-001: nothing is made world-writable."""

    rule_id = "DKF-MODE-001"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-MODE-001.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        judges = {
            COPY: _flag_findings,
            ADD: _flag_findings,
            "RUN": _chmod_findings,
        }
        outcomes = [
            judges[instruction.name](instruction)
            for instruction in dockerfile.instructions
            if instruction.name in judges
        ]
        return merge(outcomes)


class Misc001(InstructionRule):
    """MISC-001: WORKDIR is an absolute path."""

    rule_id = "DKF-MISC-001"
    keyword = "WORKDIR"

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-MISC-001.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        path = (split_words(instruction.args) or [""])[0]
        if path.startswith(ABSOLUTE_OR_VARIABLE):
            return Outcome(True)
        return Outcome(
            True, [_at(instruction, "WORKDIR is not an absolute path")]
        )


class Misc002(InstructionRule):
    """MISC-002: a relative destination comes after a WORKDIR."""

    rule_id = "DKF-MISC-002"
    keyword = (COPY, ADD)

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-MISC-002.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if instruction.json is not None:
            words = list(instruction.json)
        else:
            words = split_words(instruction.args)
        destination = words[-1] if words else ""
        if destination.startswith(ABSOLUTE_OR_VARIABLE):
            return Outcome()
        if workdir_set_before(dockerfile, stage, instruction):
            return Outcome(True)
        return Outcome(
            True,
            [
                _at(
                    instruction,
                    f"{instruction.name} to a relative destination comes "
                    "before any WORKDIR",
                )
            ],
        )


def names_admin_port(word: str) -> bool:
    """Say whether a word of EXPOSE names an administration port.

    Args:
        word: A port or a range, with an optional protocol.

    Returns:
        Whether it names one.
    """
    port = word.partition(SLASH)[0]
    low, dash, high = port.partition(DASH)
    if not low.isdigit() or (dash and not high.isdigit()):
        return False
    return any(
        int(low) <= wanted <= int(high or low) for wanted in ADMIN_PORTS
    )


class Misc003(InstructionRule):
    """MISC-003: no EXPOSE of an administration port."""

    rule_id = "DKF-MISC-003"
    keyword = "EXPOSE"

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-MISC-003.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if any(map(names_admin_port, split_words(instruction.args))):
            return Outcome(
                True,
                [_at(instruction, "EXPOSE names an administration port")],
            )
        return Outcome(True)
