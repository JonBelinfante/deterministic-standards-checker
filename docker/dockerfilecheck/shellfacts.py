"""Facts about the command of a RUN (design 4.4): its commands, constructs, pipes, programs and shell. Judges nothing."""
from typing import List, Tuple

from .parser.tree import Instruction, ShellCommand

SHELL_PROGRAMS = ("sh", "bash")


def commands(instruction: Instruction) -> Tuple[ShellCommand, ...]:
    """The commands of a shell-form instruction (every depth, in the order written), or the one command of an exec form."""
    if instruction.shell is not None:
        return instruction.shell.commands
    if instruction.json is not None:
        return (ShellCommand(instruction.json, instruction.args_line, instruction.args_column, "", 0),)
    return ()


def constructs(instruction: Instruction) -> Tuple[str, ...]:
    return tuple(c.name for c in instruction.shell.constructs) if instruction.shell is not None else ()


def program(command: ShellCommand) -> str:
    """The program a command runs: the first word that is not `NAME=value`, without its directory. Empty if there is none."""
    for word in command.words:
        if not is_assignment(word):
            return word.rsplit("/", 1)[-1]
    return ""


def programs(instruction: Instruction) -> Tuple[str, ...]:
    return tuple(program(command) for command in commands(instruction))


def pipes(instruction: Instruction) -> List[Tuple[ShellCommand, ShellCommand]]:
    """Each pipe as (the command on the left, the command on the right), both at the same depth."""
    found = []
    seen = commands(instruction)
    for index, command in enumerate(seen):
        if command.separator == "|":
            for earlier in reversed(seen[:index]):
                if earlier.depth == command.depth:
                    found.append((earlier, command))
                    break
    return found


def has_pipe(instruction: Instruction) -> bool:
    return bool(pipes(instruction))


def shell_kind(shell: Tuple[str, ...]) -> str:
    """"sh" or "bash" when the shell the RUN uses is one the RUN rules judge, else "other"."""
    name = shell[0].rsplit("/", 1)[-1] if shell else ""
    return name if name in SHELL_PROGRAMS else "other"


def has_pipefail(shell: Tuple[str, ...]) -> bool:
    """The shell is started with `-o pipefail`."""
    return any(first == "-o" and second == "pipefail" for first, second in zip(shell, shell[1:]))


def is_assignment(word: str) -> bool:
    """A word of the form NAME=value, as a command may start with."""
    name, equals, _ = word.partition("=")
    return bool(equals) and name.replace("_", "a").isalnum() and not name[:1].isdigit()


def call(command: ShellCommand) -> Tuple[str, Tuple[str, ...]]:
    """(program, arguments) of a command. `pip3` is `pip`, and `python -m pip` is `pip`, so a rule names the tool once."""
    words = list(command.words)
    while words and is_assignment(words[0]):
        words.pop(0)
    if not words:
        return "", ()
    name, arguments = words[0].rsplit("/", 1)[-1], tuple(words[1:])
    if name in ("python", "python3") and arguments[:2] == ("-m", "pip"):
        name, arguments = "pip", arguments[2:]
    return ("pip" if name == "pip3" else name), arguments


def calls(instruction: Instruction, program: str) -> List[Tuple[ShellCommand, Tuple[str, ...]]]:
    """Each command of the instruction that runs `program`, with its arguments, in the order written."""
    found = []
    for command in commands(instruction):
        name, arguments = call(command)
        if name == program:
            found.append((command, arguments))
    return found


def operands(arguments: Tuple[str, ...], takes_value: Tuple[str, ...] = ()) -> List[str]:
    """The arguments that are not options: not `-x` or `--name[=value]`, and not the value of an option in `takes_value`."""
    found = []
    skip = False
    for word in arguments:
        if skip:
            skip = False
        elif word in takes_value:
            skip = True
        elif not word.startswith("-"):
            found.append(word)
    return found
