# python-kind: library
"""One logical line to one Instruction.

See decision 005 and design 4.8. It reads the keyword, the flags, the
arguments, the form, ONBUILD and HEALTHCHECK.
"""

from __future__ import annotations

__all__ = ["parse_instruction"]

from collections.abc import Callable

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.jsonform import exec_form
from dockerfilecheck.parser.lines import BLANK, Logical
from dockerfilecheck.parser.shell import tokenise
from dockerfilecheck.parser.tree import (
    CommandForm,
    Flag,
    Instruction,
    Position,
    ShellText,
)
from dockerfilecheck.standard import (
    ADD,
    COPY,
    FLAG_INSTRUCTIONS,
    HEREDOC_INSTRUCTIONS,
    INSTRUCTIONS,
    RUN,
)

SHELL = "SHELL"
HEALTHCHECK = "HEALTHCHECK"
ONBUILD = "ONBUILD"
FROM = "FROM"
CMD = "CMD"
NONE = "NONE"
EXEC = "exec"
SHELL_FORM = "shell"
FLAG_START = "--"
COMMAND_FORMS = (RUN, CMD, "ENTRYPOINT")
JSON_FORMS = COMMAND_FORMS + (SHELL, HEALTHCHECK, COPY, ADD)
SUBCOMMANDS = (CMD, NONE)
NO_SHELL = ""
COMMANDS = "commands"
OPENERS = "openers"


def word_end(text: str, start: int) -> int:
    """Find the end of a word.

    Args:
        text: The text.
        start: The index where the word starts.

    Returns:
        The index of the first blank at or after the start, or the end
        of the text.
    """
    end = start
    while end < len(text) and text[end] not in BLANK:
        end += 1
    return end


def skip_blank(text: str, start: int) -> int:
    """Skip the blanks at an index.

    Args:
        text: The text.
        start: The index to start at.

    Returns:
        The index of the first character that is not a blank.
    """
    while start < len(text) and text[start] in BLANK:
        start += 1
    return start


def json_arguments(
    name: str, args: str, at: Position
) -> tuple[str, ...] | None:
    """Read the arguments as a JSON array of strings (the exec form).

    SHELL must have them in that form.

    Args:
        name: The instruction in upper case.
        args: The arguments.
        at: The place of the instruction, for the error.

    Returns:
        The strings, or None.

    Raises:
        ParseError: SHELL has its arguments in another form.
    """
    strings = None
    if name in JSON_FORMS and args:
        strings = exec_form(args)
    if name == SHELL and strings is None:
        raise ParseError(
            "SHELL needs its arguments as a JSON array of strings",
            at.line,
            at.column,
        )
    return strings


def read_flags(
    logical: Logical, name: str, position: int
) -> tuple[list[Flag], int]:
    """Read the `--name=value` flags of an instruction that takes them.

    Args:
        logical: The logical line.
        name: The instruction in upper case.
        position: The index where the flags may start.

    Returns:
        The flags, and the index after them.
    """
    text = logical.text
    flags = []
    if name in FLAG_INSTRUCTIONS:
        while (
            text.startswith(FLAG_START, position)
            and word_end(text, position) - position > len(FLAG_START)
        ):
            end = word_end(text, position)
            start = position + len(FLAG_START)
            flag_name, equals, value = text[start:end].partition("=")
            at = logical.position(position)
            flags.append(
                Flag(flag_name, value if equals else None, at[0], at[1])
            )
            position = skip_blank(text, end)
    return flags, position


def read_subcommand(
    text: str, name: str, position: int, at: Position
) -> tuple[str, int]:
    """Read the HEALTHCHECK subcommand.

    Any other instruction needs an argument and has no subcommand.

    Args:
        text: The text of the logical line.
        name: The instruction in upper case.
        position: The index where the subcommand may start.
        at: The place of the instruction, for the errors.

    Returns:
        The subcommand, and the index after it.

    Raises:
        ParseError: An argument or a command is missing, or the
            subcommand is not allowed.
    """
    if name != HEALTHCHECK:
        if position >= len(text):
            raise ParseError(f"{name} needs an argument", at.line, at.column)
        return "", position
    end = word_end(text, position)
    subcommand = text[position:end].upper()
    if subcommand not in SUBCOMMANDS:
        raise ParseError("HEALTHCHECK needs CMD or NONE", at.line, at.column)
    position = skip_blank(text, end)
    if subcommand == NONE and position < len(text):
        raise ParseError(
            "HEALTHCHECK NONE takes no arguments", at.line, at.column
        )
    if subcommand == CMD and position >= len(text):
        raise ParseError(
            "HEALTHCHECK CMD needs a command", at.line, at.column
        )
    return subcommand, position


def form_of(
    name: str, subcommand: str, strings: tuple[str, ...] | None
) -> str:
    """Name the form of an instruction that runs a command.

    Args:
        name: The instruction in upper case.
        subcommand: The HEALTHCHECK subcommand, or "".
        strings: The array of an exec form, or None.

    Returns:
        `exec` or `shell` for an instruction that runs a command, and
        empty for any other.
    """
    runs = name in COMMAND_FORMS or name == SHELL
    if runs or (name == HEALTHCHECK and subcommand == CMD):
        return EXEC if strings is not None else SHELL_FORM
    return ""


def shell_mode(
    name: str, subcommand: str, args: str, strings: tuple[str, ...] | None
) -> str:
    """Say what is read from the shell text of an instruction.

    Args:
        name: The instruction in upper case.
        subcommand: The HEALTHCHECK subcommand, or "".
        args: The arguments.
        strings: The array of an exec form, or None.

    Returns:
        `commands` for an instruction that runs a command, `openers`
        for COPY and ADD (only the here-document openers matter), and
        empty when the arguments are not shell.
    """
    runs = name in COMMAND_FORMS or subcommand == CMD
    if not args or strings is not None:
        return NO_SHELL
    if runs:
        return COMMANDS
    if name in HEREDOC_INSTRUCTIONS:
        return OPENERS
    return NO_SHELL


def shell_of(
    logical: Logical,
    args: str,
    position: int,
    checkpoint: Callable[[], None],
    mode: str,
) -> ShellText | None:
    """Read the shell text of an instruction whose arguments are shell.

    Args:
        logical: The logical line.
        args: The arguments.
        position: The index where the arguments start.
        checkpoint: Called at each command, so the time limit is read.
        mode: What `shell_mode` says is read.

    Returns:
        The shell text, or None.
    """
    if mode == NO_SHELL:
        return None
    shell = tokenise(
        args, lambda offset: logical.position(position + offset), checkpoint
    )
    if mode == OPENERS:
        shell = ShellText((), (), shell.markers)
    return shell


def check_keyword(name: str, at: Position, *, in_onbuild: bool) -> None:
    """Refuse a keyword that is not allowed here.

    Args:
        name: The keyword in upper case.
        at: The place of the keyword.
        in_onbuild: Whether the instruction is the trigger of an
            ONBUILD.

    Raises:
        ParseError: The keyword is unknown, or ONBUILD cannot trigger
            it.
    """
    if name not in INSTRUCTIONS:
        raise ParseError("an unknown instruction", at.line, at.column)
    if in_onbuild and name in (ONBUILD, FROM):
        raise ParseError(
            f"ONBUILD cannot trigger {name}", at.line, at.column
        )


def args_position(logical: Logical, position: int) -> Position:
    """Find the place where the arguments start.

    Args:
        logical: The logical line.
        position: The index where the arguments start.

    Returns:
        The place. For no arguments it is the last character.
    """
    last = len(logical.text) - 1
    return Position(*logical.position(min(position, last)))


def command_of(
    logical: Logical,
    name: str,
    subcommand: str,
    position: int,
    checkpoint: Callable[[], None],
) -> CommandForm:
    """Read how an instruction gives its command.

    Args:
        logical: The logical line.
        name: The instruction in upper case.
        subcommand: The HEALTHCHECK subcommand, or "".
        position: The index where the arguments start.
        checkpoint: Called at each command, so the time limit is read.

    Returns:
        The form, the array, the shell text and the subcommand.
    """
    args = logical.text[position:]
    at = Position(*logical.position(0))
    strings = json_arguments(name, args, at)
    mode = shell_mode(name, subcommand, args, strings)
    return CommandForm(
        form_of(name, subcommand, strings),
        strings,
        shell_of(logical, args, position, checkpoint, mode),
        subcommand,
    )


def read_keyword(
    logical: Logical, *, in_onbuild: bool
) -> tuple[str, int, Position]:
    """Read the keyword of an instruction.

    Args:
        logical: The logical line.
        in_onbuild: Whether the line is the trigger of an ONBUILD.

    Returns:
        The keyword as written, the index after it, and its place.
    """
    at = Position(*logical.position(0))
    end = word_end(logical.text, 0)
    keyword = logical.text[:end]
    check_keyword(keyword.upper(), at, in_onbuild=in_onbuild)
    return keyword, end, at


def parse_instruction(
    logical: Logical,
    checkpoint: Callable[[], None],
    *,
    in_onbuild: bool = False,
) -> Instruction:
    """Read one logical line as one instruction.

    Args:
        logical: The logical line.
        checkpoint: Called at each command, so the time limit is read.
        in_onbuild: Whether the line is the trigger of an ONBUILD.

    Returns:
        The instruction.
    """
    keyword, end, at = read_keyword(logical, in_onbuild=in_onbuild)
    name = keyword.upper()
    position = skip_blank(logical.text, end)
    flags, position = read_flags(logical, name, position)
    subcommand, position = read_subcommand(
        logical.text, name, position, at
    )
    onbuild = None
    if name == ONBUILD:
        onbuild = parse_instruction(
            logical.tail(position), checkpoint, in_onbuild=True
        )
    return Instruction(
        keyword,
        tuple(flags),
        logical.text[position:],
        at,
        args_position(logical, position),
        command_of(logical, name, subcommand, position, checkpoint),
        onbuild=onbuild,
        end_line=logical.end_line,
    )
