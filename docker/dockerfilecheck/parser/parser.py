# python-kind: library
"""The one entry point of the parser (design 4.8).

Text goes in, and a tree or a `ParseError` comes out. Nothing is
expanded, run or fetched.
"""

from __future__ import annotations

__all__ = ["no_checkpoint", "parse"]

from collections.abc import Callable
from dataclasses import replace

from dockerfilecheck.parser.directives import read_directives
from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.heredoc import read_bodies
from dockerfilecheck.parser.instructions import parse_instruction
from dockerfilecheck.parser.lines import LineReader
from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage

BYTE_ORDER_MARK = "﻿"
NEWLINE = "\n"
CARRIAGE_RETURN = "\r"
AS = "AS"
FROM = "FROM"
FROM_AS_WORDS = 3


def no_checkpoint() -> None:
    """Do nothing, for a parse that has no time limit."""


def stage_of(
    index: int, instruction: Instruction, body: list[Instruction]
) -> Stage:
    """Make a stage from its FROM and the instructions after it.

    Args:
        index: The place of the stage, from 0.
        instruction: The FROM instruction.
        body: The instructions after the FROM.

    Returns:
        The stage.

    Raises:
        ParseError: The FROM does not have the form `image` or
            `image AS name`.
    """
    words = instruction.args.split()
    if len(words) == 1:
        base, name = words[0], None
    elif len(words) == FROM_AS_WORDS and words[1].upper() == AS:
        base, name = words[0], words[2].lower()
    else:
        raise ParseError(
            "FROM needs an image, and optionally AS and a name",
            instruction.line,
            instruction.column,
        )
    return Stage(index, name, base, instruction, tuple(body))


def place(
    instruction: Instruction,
    current: tuple[Instruction, list[Instruction]] | None,
    preamble: list[Instruction],
    stages: list[Stage],
) -> tuple[Instruction, list[Instruction]] | None:
    """Put an instruction before the first stage or in the open one.

    A FROM closes the open stage and opens another.

    Args:
        instruction: The instruction.
        current: The open stage as its FROM and its instructions, or
            None.
        preamble: The instructions before the first FROM, which is
            added to.
        stages: The closed stages, which is added to.

    Returns:
        The open stage as its FROM and its instructions.
    """
    if instruction.name == FROM:
        if current is not None:
            stages.append(stage_of(len(stages), current[0], current[1]))
        return (instruction, [])
    if current is None:
        preamble.append(instruction)
    else:
        current[1].append(instruction)
    return current


def read_instructions(
    reader: LineReader, checkpoint: Callable[[], None]
) -> tuple[list[Instruction], list[Instruction], list[Stage]]:
    """Read every instruction from the logical lines.

    Args:
        reader: The reader of the lines.
        checkpoint: Called often, so the time limit is read.

    Returns:
        Every instruction, those before the first FROM, and the stages.
    """
    everything: list[Instruction] = []
    preamble: list[Instruction] = []
    stages: list[Stage] = []
    current = None
    checkpoint()
    logical = reader.next_logical()
    while logical is not None:
        instruction = parse_instruction(logical, checkpoint)
        markers = instruction.shell.markers if instruction.shell else ()
        if markers:
            instruction = replace(
                instruction,
                heredocs=read_bodies(reader, markers),
                end_line=reader.index,
            )
        everything.append(instruction)
        current = place(instruction, current, preamble, stages)
        checkpoint()
        logical = reader.next_logical()
    if current is not None:
        stages.append(stage_of(len(stages), current[0], current[1]))
    if stages:
        stages[-1] = replace(stages[-1], is_final=True)
    return everything, preamble, stages


def parse(
    text: str, checkpoint: Callable[[], None] = no_checkpoint
) -> Dockerfile:
    """Parse Dockerfile text.

    Args:
        text: The text.
        checkpoint: Called often, so the caller can stop a file that
            takes too long.

    Returns:
        The tree.
    """
    if text.startswith(BYTE_ORDER_MARK):
        text = text[1:]
    ended_with_newline = text == "" or text.endswith(NEWLINE)
    lines = [
        line[:-1] if line.endswith(CARRIAGE_RETURN) else line
        for line in text.split(NEWLINE)
    ]
    if text.endswith(NEWLINE) or text == "":
        lines.pop()
    directives, escape, taken = read_directives(lines)
    reader = LineReader(lines, escape, taken)
    everything, preamble, stages = read_instructions(reader, checkpoint)
    return Dockerfile(
        directives,
        tuple(reader.comments),
        tuple(preamble),
        tuple(stages),
        tuple(everything),
        ended_with_newline,
    )
