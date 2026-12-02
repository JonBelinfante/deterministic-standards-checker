"""STRUCT: the file can be read, says what it needs to say first, and is a kind of Dockerfile this version judges
(standard section 2; STRUCT-001 to STRUCT-007). A rule here says where; the text, reason and fix are in rules.json."""
from typing import List, Optional, Tuple

from ..parser.tree import Dockerfile, Instruction
from ..sources import SourceFile
from ..target import windows_location
from .base import Finding, InstructionRule, Outcome, Rule, TreeRule

BOM = b"\xef\xbb\xbf"
SYNTAX_DIRECTIVE = "docker/dockerfile:1"
# The flags that only BuildKit knows (STRUCT-005): (instruction, flag).
BUILDKIT_FLAGS = (("RUN", "mount"), ("COPY", "link"), ("ADD", "checksum"))


class Struct001(Rule):
    rule_id = "DKF-STRUCT-001"

    def check_source(self, source: SourceFile) -> Outcome:
        error = source.parse_error
        if error is None:
            return Outcome(True)
        return Outcome(True, [Finding(error.line, error.column, error.message)])


def _position(raw: bytes, offset: int) -> Tuple[int, int]:
    """The 1-based line and byte column of a byte offset."""
    line = raw.count(b"\n", 0, offset) + 1
    return line, offset - (raw.rfind(b"\n", 0, offset) + 1) + 1


class Struct002(Rule):
    rule_id = "DKF-STRUCT-002"

    def check_source(self, source: SourceFile) -> Outcome:
        raw = source.raw
        found: List[Finding] = []
        if raw.startswith(BOM):
            found.append(Finding(1, 1, "the file starts with a byte-order mark"))
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as error:
            line, column = _position(raw, error.start)
            found.append(Finding(line, column, "the file is not valid UTF-8"))
        offset = raw.find(b"\r")
        if offset >= 0:
            line, column = _position(raw, offset)
            found.append(Finding(line, column, "the file uses CRLF line endings"))
        if raw and not raw.endswith(b"\n"):
            line, column = _position(raw, len(raw))
            found.append(Finding(line, column, "the file does not end with a newline"))
        return Outcome(True, found)


class Struct003(TreeRule):
    rule_id = "DKF-STRUCT-003"

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        if not dockerfile.instructions:
            return Outcome()
        first = dockerfile.instructions[0]
        if first.name in ("FROM", "ARG"):
            return Outcome(True)
        return Outcome(True, [Finding(first.line, first.column, f"the first instruction is {first.name}, not FROM or ARG")])


class Struct004(TreeRule):
    rule_id = "DKF-STRUCT-004"

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        if not dockerfile.instructions:
            return Outcome()
        found = []
        for instruction in dockerfile.instructions:
            for each in (instruction, instruction.onbuild):
                if each is not None and each.keyword != each.keyword.upper():
                    found.append(Finding(each.line, each.column, f"{each.name} is not written in upper case"))
        return Outcome(True, found)


def buildkit_use(instruction: Instruction) -> Optional[Tuple[int, int, str]]:
    """Where an instruction uses BuildKit-only syntax: (line, column, what), or None."""
    for flag in instruction.flags:
        if (instruction.name, flag.name) in BUILDKIT_FLAGS:
            return flag.line, flag.column, f"{instruction.name} --{flag.name}"
    if instruction.name in ("RUN", "COPY") and instruction.heredocs:
        heredoc = instruction.heredocs[0]
        return heredoc.line, heredoc.column, f"a {instruction.name} here-document"
    return None


class Struct005(TreeRule):
    rule_id = "DKF-STRUCT-005"

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        uses = [use for use in map(buildkit_use, dockerfile.instructions) if use is not None]
        if not uses:
            return Outcome()
        if any(d.name == "syntax" and d.line == 1 and d.value == SYNTAX_DIRECTIVE for d in dockerfile.directives):
            return Outcome(True)
        line, column, what = uses[0]
        return Outcome(True, [Finding(line, column, f"{what} is BuildKit-only syntax and line 1 is not `# syntax={SYNTAX_DIRECTIVE}`")])


class Struct006(InstructionRule):
    rule_id = "DKF-STRUCT-006"
    keyword = "ONBUILD"
    include_preamble = True

    def check_instruction(self, instruction, stage, dockerfile, source) -> Outcome:
        return Outcome(True, [Finding(instruction.line, instruction.column, "ONBUILD is used")])


class Struct007(TreeRule):
    rule_id = "DKF-STRUCT-007"

    def check_tree(self, dockerfile: Dockerfile, source: SourceFile) -> Outcome:
        where = windows_location(dockerfile)
        if where is None:
            return Outcome(True)
        return Outcome(True, [Finding(where[0], where[1], "the file builds a Windows image, which version 1 does not judge")])
