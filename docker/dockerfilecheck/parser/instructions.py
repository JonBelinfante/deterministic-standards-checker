"""One logical line to one Instruction (decision 005; design 4.8): keyword, flags, arguments, form, ONBUILD, HEALTHCHECK."""
from typing import Callable, Optional

from ..standard import FLAG_INSTRUCTIONS, HEREDOC_INSTRUCTIONS, INSTRUCTIONS
from .errors import ParseError
from .jsonform import exec_form
from .lines import Logical
from .shell import tokenise
from .tree import Flag, Instruction, ShellText

BLANK = " \t"
COMMAND_FORMS = ("RUN", "CMD", "ENTRYPOINT")


def _word_end(text: str, start: int) -> int:
    end = start
    while end < len(text) and text[end] not in BLANK:
        end += 1
    return end


def _skip_blank(text: str, start: int) -> int:
    while start < len(text) and text[start] in BLANK:
        start += 1
    return start


def parse_instruction(logical: Logical, checkpoint: Callable[[], None], in_onbuild: bool = False) -> Instruction:
    text = logical.text
    line, column = logical.position(0)
    keyword_end = _word_end(text, 0)
    keyword = text[:keyword_end]
    name = keyword.upper()
    if name not in INSTRUCTIONS:
        raise ParseError("an unknown instruction", line, column)
    if in_onbuild and name in ("ONBUILD", "FROM"):
        raise ParseError(f"ONBUILD cannot trigger {name}", line, column)
    position = _skip_blank(text, keyword_end)
    flags, position = _read_flags(logical, name, position)
    subcommand, position = _read_subcommand(text, name, position, line, column)
    args = text[position:]
    args_line, args_column = logical.position(position if position < len(text) else len(text) - 1)
    onbuild = parse_instruction(logical.tail(position), checkpoint, in_onbuild=True) if name == "ONBUILD" else None
    json = _json_arguments(name, args, line, column)
    shell = _shell_of(logical, name, subcommand, args, json, position, checkpoint)
    return Instruction(keyword, tuple(flags), args, _form(name, subcommand, json), json, line, column, args_line, args_column,
                       shell=shell, subcommand=subcommand, onbuild=onbuild, end_line=logical.end_line)


def _json_arguments(name: str, args: str, line: int, column: int):
    """The arguments read as a JSON array of strings (the exec form), or None; SHELL must have them in that form."""
    json = exec_form(args) if name in COMMAND_FORMS + ("SHELL", "HEALTHCHECK", "COPY", "ADD") and args else None
    if name == "SHELL" and json is None:
        raise ParseError("SHELL needs its arguments as a JSON array of strings", line, column)
    return json


def _read_flags(logical: Logical, name: str, position: int) -> tuple:
    """(the `--name=value` flags, the position after them) for an instruction that takes flags."""
    text = logical.text
    flags = []
    if name in FLAG_INSTRUCTIONS:
        while text.startswith("--", position) and _word_end(text, position) - position > 2:
            end = _word_end(text, position)
            flag_name, equals, value = text[position + 2:end].partition("=")
            flag_line, flag_column = logical.position(position)
            flags.append(Flag(flag_name, value if equals else None, flag_line, flag_column))
            position = _skip_blank(text, end)
    return flags, position


def _read_subcommand(text: str, name: str, position: int, line: int, column: int) -> tuple:
    """(the HEALTHCHECK subcommand, the position after it); any other instruction needs an argument and has no subcommand."""
    if name != "HEALTHCHECK":
        if position >= len(text):
            raise ParseError(f"{name} needs an argument", line, column)
        return "", position
    word_end = _word_end(text, position)
    subcommand = text[position:word_end].upper()
    if subcommand not in ("CMD", "NONE"):
        raise ParseError("HEALTHCHECK needs CMD or NONE", line, column)
    position = _skip_blank(text, word_end)
    if subcommand == "NONE" and position < len(text):
        raise ParseError("HEALTHCHECK NONE takes no arguments", line, column)
    if subcommand == "CMD" and position >= len(text):
        raise ParseError("HEALTHCHECK CMD needs a command", line, column)
    return subcommand, position


def _form(name: str, subcommand: str, json) -> str:
    """`exec` or `shell` for an instruction that runs a command; empty for any other."""
    if name in COMMAND_FORMS or name == "SHELL" or (name == "HEALTHCHECK" and subcommand == "CMD"):
        return "exec" if json is not None else "shell"
    return ""


def _shell_of(logical: Logical, name: str, subcommand: str, args: str, json, position: int, checkpoint) -> Optional[ShellText]:
    """The shell text of an instruction whose arguments are shell, or None."""
    if not (args and json is None and (name in HEREDOC_INSTRUCTIONS or name in COMMAND_FORMS or subcommand == "CMD")):
        return None
    shell = tokenise(args, lambda offset: logical.position(position + offset), checkpoint)
    if name not in COMMAND_FORMS and subcommand != "CMD":
        shell = ShellText((), (), shell.markers)   # COPY and ADD: only the here-document openers matter
    return shell
