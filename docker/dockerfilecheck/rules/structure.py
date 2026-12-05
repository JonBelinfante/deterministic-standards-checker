# python-kind: library
"""STRUCT: the file can be read and is a kind this version judges.

It also says what it needs to say first (standard section 2; STRUCT-001
to STRUCT-007). A rule here says where; the text, reason and fix are in
rules.json.
"""

from __future__ import annotations

__all__ = [
    "BUILDKIT_FLAGS",
    "Struct001",
    "Struct002",
    "Struct003",
    "Struct004",
    "Struct005",
    "Struct006",
    "Struct007",
    "buildkit_use",
]

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.rules.base import (
    Finding,
    InstructionRule,
    Outcome,
    Rule,
    TreeRule,
)
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.target import windows_location

BOM = b"\xef\xbb\xbf"
SYNTAX_DIRECTIVE = "docker/dockerfile:1"
# The flags that only BuildKit knows (STRUCT-005): the instruction and
# the flag.
BUILDKIT_FLAGS = (("RUN", "mount"), ("COPY", "link"), ("ADD", "checksum"))
HEREDOC_INSTRUCTIONS = ("RUN", "COPY")
FIRST_INSTRUCTIONS = ("FROM", "ARG")
LINE_FEED = b"\n"


class Struct001(Rule):
    """STRUCT-001: the file parses as a Dockerfile."""

    rule_id = "DKF-STRUCT-001"

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the file against DKF-STRUCT-001.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        error = source.parse_error
        if error is None:
            return Outcome(True)
        return Outcome(
            True, [Finding(error.line, error.column, error.message)]
        )


def _position(raw: bytes, offset: int) -> tuple[int, int]:
    # The line and byte column, counted from 1, of a byte offset.
    line = raw.count(LINE_FEED, 0, offset) + 1
    return line, offset - (raw.rfind(LINE_FEED, 0, offset) + 1) + 1


def _finding_at(raw: bytes, offset: int, detail: str) -> Finding:
    # A finding at a byte offset.
    line, column = _position(raw, offset)
    return Finding(line, column, detail)


def _encoding_findings(raw: bytes) -> list[Finding]:
    # The findings about the byte-order mark and UTF-8.
    found = []
    if raw.startswith(BOM):
        found.append(Finding(1, 1, "the file starts with a byte-order mark"))
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as error:
        found.append(
            _finding_at(raw, error.start, "the file is not valid UTF-8")
        )
    return found


def _line_ending_findings(raw: bytes) -> list[Finding]:
    # The findings about CRLF and the last line feed.
    found = []
    offset = raw.find(b"\r")
    if offset >= 0:
        found.append(
            _finding_at(raw, offset, "the file uses CRLF line endings")
        )
    if raw and not raw.endswith(LINE_FEED):
        found.append(
            _finding_at(raw, len(raw), "the file does not end with a newline")
        )
    return found


class Struct002(Rule):
    """STRUCT-002: UTF-8, no byte-order mark, LF endings, a newline."""

    rule_id = "DKF-STRUCT-002"

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the file against DKF-STRUCT-002.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        raw = source.raw
        return Outcome(
            True, _encoding_findings(raw) + _line_ending_findings(raw)
        )


class Struct003(TreeRule):
    """STRUCT-003: the first instruction is FROM or ARG."""

    rule_id = "DKF-STRUCT-003"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-STRUCT-003.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if not dockerfile.instructions:
            return Outcome()
        first = dockerfile.instructions[0]
        if first.name in FIRST_INSTRUCTIONS:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    first.line,
                    first.column,
                    f"the first instruction is {first.name}, "
                    "not FROM or ARG",
                )
            ],
        )


def _lower_case_findings(instruction: Instruction) -> list[Finding]:
    # A finding for the instruction, or its ONBUILD trigger, whose
    # keyword is not in upper case.
    return [
        Finding(
            each.line,
            each.column,
            f"{each.name} is not written in upper case",
        )
        for each in (instruction, instruction.onbuild)
        if each is not None and each.keyword != each.keyword.upper()
    ]


class Struct004(TreeRule):
    """STRUCT-004: instruction keywords are upper case."""

    rule_id = "DKF-STRUCT-004"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-STRUCT-004.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if not dockerfile.instructions:
            return Outcome()
        found = []
        for instruction in dockerfile.instructions:
            found += _lower_case_findings(instruction)
        return Outcome(True, found)


def buildkit_use(instruction: Instruction) -> tuple[int, int, str] | None:
    """Find where an instruction uses BuildKit-only syntax.

    Args:
        instruction: The instruction.

    Returns:
        The line, the column and what is used, or None.
    """
    for flag in instruction.flags:
        if (instruction.name, flag.name) in BUILDKIT_FLAGS:
            return flag.line, flag.column, f"{instruction.name} --{flag.name}"
    if instruction.name in HEREDOC_INSTRUCTIONS and instruction.heredocs:
        heredoc = instruction.heredocs[0]
        return (
            heredoc.line,
            heredoc.column,
            f"a {instruction.name} here-document",
        )
    return None


class Struct005(TreeRule):
    """STRUCT-005: BuildKit-only syntax has the syntax directive."""

    rule_id = "DKF-STRUCT-005"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-STRUCT-005.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        uses = [
            use
            for use in map(buildkit_use, dockerfile.instructions)
            if use is not None
        ]
        if not uses:
            return Outcome()
        if any(
            item.name == "syntax"
            and item.line == 1
            and item.value == SYNTAX_DIRECTIVE
            for item in dockerfile.directives
        ):
            return Outcome(True)
        line, column, what = uses[0]
        return Outcome(
            True,
            [
                Finding(
                    line,
                    column,
                    f"{what} is BuildKit-only syntax and line 1 is not "
                    f"`# syntax={SYNTAX_DIRECTIVE}`",
                )
            ],
        )


class Struct006(InstructionRule):
    """STRUCT-006: there is no ONBUILD."""

    rule_id = "DKF-STRUCT-006"
    keyword = "ONBUILD"
    include_preamble = True

    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction against DKF-STRUCT-006.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(
            True,
            [Finding(instruction.line, instruction.column, "ONBUILD is used")],
        )


class Struct007(TreeRule):
    """STRUCT-007: the file does not build a Windows image."""

    rule_id = "DKF-STRUCT-007"

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the file against DKF-STRUCT-007.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        where = windows_location(dockerfile)
        if where is None:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    where[0],
                    where[1],
                    "the file builds a Windows image, which version 1 does "
                    "not judge",
                )
            ],
        )
