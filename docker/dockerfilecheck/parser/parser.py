"""The one entry point of the parser (design 4.8): text in, a tree or a ParseError out. Nothing is expanded, run or fetched."""
from dataclasses import replace
from typing import Callable, List, Optional, Tuple

from .directives import read_directives
from .errors import ParseError
from .heredoc import read_bodies
from .instructions import parse_instruction
from .lines import LineReader
from .tree import Dockerfile, Instruction, Stage


def _stage(index: int, instruction: Instruction, body: List[Instruction]) -> Stage:
    words = instruction.args.split()
    if len(words) == 1:
        base, name = words[0], None
    elif len(words) == 3 and words[1].upper() == "AS":
        base, name = words[0], words[2].lower()
    else:
        raise ParseError("FROM needs an image, and optionally AS and a name", instruction.line, instruction.column)
    return Stage(index, name, base, instruction, tuple(body))


def _read_instructions(reader: LineReader, checkpoint: Callable[[], None]) -> tuple:
    """(every instruction, those before the first FROM, the stages) read from the logical lines."""
    everything: List[Instruction] = []
    preamble: List[Instruction] = []
    stages: List[Stage] = []
    current: Optional[Tuple[Instruction, List[Instruction]]] = None
    while True:
        checkpoint()
        logical = reader.next_logical()
        if logical is None:
            break
        instruction = parse_instruction(logical, checkpoint)
        if instruction.shell is not None and instruction.shell.markers:
            instruction = replace(instruction, heredocs=read_bodies(reader, instruction.shell.markers),
                                  end_line=reader.index)
        everything.append(instruction)
        current = _place(instruction, current, preamble, stages)
    if current is not None:
        stages.append(_stage(len(stages), current[0], current[1]))
    if stages:
        stages[-1] = replace(stages[-1], is_final=True)
    return everything, preamble, stages


def _place(instruction: Instruction, current, preamble: List[Instruction], stages: List[Stage]):
    """Put an instruction before the first stage or in the open one; a FROM closes the open stage and opens another.
    Returns the open stage as (its FROM, its instructions)."""
    if instruction.name == "FROM":
        if current is not None:
            stages.append(_stage(len(stages), current[0], current[1]))
        return (instruction, [])
    if current is None:
        preamble.append(instruction)
    else:
        current[1].append(instruction)
    return current


def parse(text: str, checkpoint: Callable[[], None] = lambda: None) -> Dockerfile:
    """Parse Dockerfile text. `checkpoint` is called often, so the caller can stop a file that takes too long."""
    if text.startswith("﻿"):
        text = text[1:]
    ended_with_newline = text == "" or text.endswith("\n")
    lines = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
    if text.endswith("\n") or text == "":
        lines.pop()
    directives, escape, taken = read_directives(lines)
    reader = LineReader(lines, escape, taken)
    everything, preamble, stages = _read_instructions(reader, checkpoint)
    return Dockerfile(directives, tuple(reader.comments), tuple(preamble), tuple(stages), tuple(everything), ended_with_newline)
