"""HLTH, LABEL, ENV, MODE and MISC: health checks, label keys, environment and arguments, file modes, the working directory and
ports (standard sections 12 to 16). A rule here says where; the text, reason and fix are in rules.json."""
from typing import List, Optional

from ..images import variables
from ..names import dns_label_problem
from ..parser.words import split_words
from ..parser.tree import Dockerfile, Instruction, Stage
from ..shellfacts import call, commands
from ..sources import SourceFile
from ..stages import declarations, global_args, is_legacy_form, stage_args, workdir_set_before
from ..standard import ADMIN_PORTS
from .base import Finding, InstructionRule, Outcome, StageRule, TreeRule
from .copying import copy_sources


def at(instruction: Instruction, text: str) -> Finding:
    return Finding(instruction.line, instruction.column, text)


class Hlth001(InstructionRule):
    rule_id = "DKF-HLTH-001"
    keyword = "HEALTHCHECK"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if instruction.subcommand != "CMD":
            return Outcome()
        if instruction.json is not None:
            last = instruction.json[-1].strip() if instruction.json else ""
            always_passes = last.endswith(("|| true", "|| exit 0"))
        else:
            seen = commands(instruction)
            always_passes = bool(seen) and seen[-1].separator == "||" and seen[-1].words in (("true",), ("exit", "0"))
        if always_passes:
            return Outcome(True, [at(instruction, "this HEALTHCHECK ends in a command that makes it always pass")])
        return Outcome(True)


class Label001(InstructionRule):
    rule_id = "DKF-LABEL-001"
    keyword = "LABEL"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        found = []
        for key, _ in declarations(instruction):
            parts = key.split(".")
            if "$" in key:
                continue
            if len(parts) < 3 or any(dns_label_problem(part) for part in parts):
                found.append(at(instruction, f"the label key `{key}` is not a reverse-DNS name of at least three parts"))
        return Outcome(True, found)


class Env001(InstructionRule):
    rule_id = "DKF-ENV-001"
    keyword = "ENV"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if is_legacy_form(instruction):
            return Outcome(True, [at(instruction, "ENV is written KEY value, not KEY=value")])
        return Outcome(True)


class Env002(StageRule):
    rule_id = "DKF-ENV-002"

    def check_stage(self, stage: Stage, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        globals_ = global_args(dockerfile)
        if not globals_:
            return Outcome()
        known = set()
        reported = set()
        found = []
        for instruction in stage.instructions:
            if instruction.name in ("ARG", "ENV"):
                known.update(name for name, _ in declarations(instruction))
            for name in self._undeclared_uses(instruction, globals_, known, reported):
                reported.add(name)
                found.append(at(instruction, f"{instruction.name} uses ${{{name}}}, a global ARG that stage {stage.index + 1} does not declare"))
        return Outcome(True, found)

    @staticmethod
    def _undeclared_uses(instruction, globals_, known: set, reported: set) -> list:
        """The global ARG names an instruction uses that the stage has not declared and that are not yet reported."""
        names = [name for name, _ in variables(instruction.args) if name in globals_ and name not in known and name not in reported]
        return list(dict.fromkeys(names))


def world_writable(mode: str) -> bool:
    """A numeric mode whose last digit has the write bit, or a symbolic one that adds write for `o` or `a`."""
    if mode.isdigit():
        return all(c in "01234567" for c in mode) and int(mode[-1]) & 2 != 0
    return any(_adds_write_for_others(clause) for clause in mode.split(","))


def _adds_write_for_others(clause: str) -> bool:
    """A symbolic clause such as `o+w` or `a=rw` that gives write to others or to all."""
    position = next((i for i, c in enumerate(clause) if c in "+-="), -1)
    if position < 0 or clause[position] == "-":
        return False
    who, permissions = clause[:position], clause[position + 1:]
    return "w" in permissions and ("o" in who or "a" in who)


class Mode001(TreeRule):
    rule_id = "DKF-MODE-001"

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        found: List[Finding] = []
        judged = False
        judges = {"COPY": self._flag_findings, "ADD": self._flag_findings, "RUN": self._chmod_findings}
        for instruction in dockerfile.instructions:
            if instruction.name in judges:
                applies, more = judges[instruction.name](instruction)
                judged = judged or applies
                found += more
        return Outcome(judged, found)

    @staticmethod
    def _flag_findings(instruction) -> tuple:
        """(whether a `--chmod` flag is present, a finding for each that is world-writable)."""
        flags = [flag for flag in instruction.flags if flag.name == "chmod"]
        return bool(flags), [Finding(flag.line, flag.column, f"{instruction.name} --chmod makes a file world-writable")
                             for flag in flags if flag.value is not None and world_writable(flag.value)]

    @staticmethod
    def _chmod_findings(instruction) -> tuple:
        """(whether a `chmod` command is present, a finding for each whose mode is world-writable)."""
        found, judged = [], False
        for command in commands(instruction):
            program, arguments = call(command)
            if program == "chmod":
                judged = True
                modes = [a for a in arguments if not a.startswith("-")]
                if modes and world_writable(modes[0]):
                    found.append(Finding(command.line, command.column, "chmod makes a file world-writable"))
        return judged, found


class Misc001(InstructionRule):
    rule_id = "DKF-MISC-001"
    keyword = "WORKDIR"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        path = (split_words(instruction.args) or [""])[0]
        if path.startswith(("/", "$")):
            return Outcome(True)
        return Outcome(True, [at(instruction, "WORKDIR is not an absolute path")])


class Misc002(InstructionRule):
    rule_id = "DKF-MISC-002"
    keyword = ("COPY", "ADD")

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        words = list(instruction.json) if instruction.json is not None else split_words(instruction.args)
        destination = words[-1] if words else ""
        if destination.startswith(("/", "$")):
            return Outcome()
        if workdir_set_before(dockerfile, stage, instruction):
            return Outcome(True)
        return Outcome(True, [at(instruction, f"{instruction.name} to a relative destination comes before any WORKDIR")])


def names_admin_port(word: str) -> bool:
    port = word.partition("/")[0]
    low, dash, high = port.partition("-")
    if not low.isdigit() or (dash and not high.isdigit()):
        return False
    return any(int(low) <= wanted <= int(high or low) for wanted in ADMIN_PORTS)


class Misc003(InstructionRule):
    rule_id = "DKF-MISC-003"
    keyword = "EXPOSE"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if any(names_admin_port(word) for word in split_words(instruction.args)):
            return Outcome(True, [at(instruction, "EXPOSE names an administration port")])
        return Outcome(True)
