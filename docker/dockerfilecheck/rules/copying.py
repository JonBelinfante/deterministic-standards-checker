"""COPY and LAYER: files come into the image in a way that shows what is copied, and the build cache is used as it is meant to
be (standard sections 8 and 9; COPY-001 to COPY-003, LAYER-001). A rule here says where; the text, reason and fix are in rules.json."""
from typing import List

from ..parser.tree import Instruction, Stage
from ..shellfacts import calls, operands
from ..sources import SourceFile
from ..standard import ARCHIVE_SUFFIXES
from .base import Finding, InstructionRule, Outcome, StageRule
from .packages import PIP_VALUE_OPTIONS

URL_SCHEMES = ("http://", "https://", "ftp://")
WHOLE_CONTEXT = (".", "./")


def copy_sources(instruction: Instruction) -> List[str]:
    """The source words of a COPY or ADD: every word but the last (the destination), as a JSON array or as written."""
    words = list(instruction.json) if instruction.json is not None else instruction.args.split()
    return words[:-1]


def is_url(source: str) -> bool:
    return source.lower().startswith(URL_SCHEMES)


class Copy001(InstructionRule):
    rule_id = "DKF-COPY-001"
    keyword = "ADD"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        local = [word for word in copy_sources(instruction) if not is_url(word)]
        if all(word.lower().endswith(ARCHIVE_SUFFIXES) for word in local):
            return Outcome(True)
        return Outcome(True, [Finding(instruction.line, instruction.column, "ADD is used for something other than a local archive")])


class Copy002(InstructionRule):
    rule_id = "DKF-COPY-002"
    keyword = "ADD"

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if any(is_url(word) for word in copy_sources(instruction)):
            return Outcome(True, [Finding(instruction.line, instruction.column, "ADD fetches a URL")])
        return Outcome(True)


def copies_whole_context(instruction: Instruction) -> bool:
    """A COPY of the build context itself (`COPY . dest`), not from another stage."""
    return (instruction.name == "COPY" and not any(flag.name == "from" for flag in instruction.flags)
            and any(word in WHOLE_CONTEXT for word in copy_sources(instruction)))


class Copy003(InstructionRule):
    rule_id = "DKF-COPY-003"
    keyword = "COPY"
    final_only = True

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if copies_whole_context(instruction):
            return Outcome(True, [Finding(instruction.line, instruction.column, "the final stage copies the whole build context")])
        return Outcome(True)


def installs_dependencies(instruction: Instruction) -> bool:
    """A `RUN` that installs the project's dependencies (not the project itself): pip with a requirements file or named
    packages, npm or yarn install or ci, go mod download, bundle install, cargo fetch, a Maven dependency goal."""
    return instruction.name == "RUN" and any(check(instruction) for check in DEPENDENCY_INSTALLS)


def _pip_installs(instruction: Instruction) -> bool:
    """`pip install` with a requirements file or with named packages (a path or `.` is the project itself)."""
    return any(args[:1] == ("install",) and (any(a in ("-r", "--requirement") for a in args)
                                             or any("/" not in w and not w.startswith(".") for w in operands(args[1:], PIP_VALUE_OPTIONS)))
               for _, args in calls(instruction, "pip"))


def _npm_installs(instruction: Instruction) -> bool:
    return any(args[:1] and args[0] in ("install", "i", "ci") for _, args in calls(instruction, "npm"))


def _yarn_or_bundle_installs(instruction: Instruction) -> bool:
    return any(args[:1] == ("install",) for _, args in calls(instruction, "yarn") + calls(instruction, "bundle"))


def _go_downloads(instruction: Instruction) -> bool:
    return any(args[:2] == ("mod", "download") for _, args in calls(instruction, "go"))


def _cargo_fetches(instruction: Instruction) -> bool:
    return any(args[:1] == ("fetch",) for _, args in calls(instruction, "cargo"))


def _maven_resolves(instruction: Instruction) -> bool:
    return any(arg.startswith("dependency:") for _, args in calls(instruction, "mvn") for arg in args)


DEPENDENCY_INSTALLS = (_pip_installs, _npm_installs, _yarn_or_bundle_installs, _go_downloads, _cargo_fetches, _maven_resolves)


class Layer001(StageRule):
    rule_id = "DKF-LAYER-001"

    def check_stage(self, stage: Stage, dockerfile, source: SourceFile) -> Outcome:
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
                    found.append(Finding(whole.line, whole.column, "the whole build context is copied before dependencies are installed"))
                    break
        return Outcome(whole is not None or installed_first, found)
