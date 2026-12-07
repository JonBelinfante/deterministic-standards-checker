# python-kind: library
"""Facts about the command of a RUN (design 4.4).

Its commands, constructs, pipes, programs and shell. The module judges
nothing.
"""

from __future__ import annotations

__all__ = [
    "SHELL_PROGRAMS",
    "call",
    "calls",
    "commands",
    "constructs",
    "has_pipe",
    "has_pipefail",
    "is_assignment",
    "operands",
    "pipes",
    "program",
    "programs",
    "shell_kind",
]

from dockerfilecheck.parser.tree import Instruction, ShellCommand

SHELL_PROGRAMS = ("sh", "bash")
SLASH = "/"
PIPE = "|"
PIP = "pip"
PYTHON = ("python", "python3")


def commands(instruction: Instruction) -> tuple[ShellCommand, ...]:
    """Give the commands of an instruction.

    Args:
        instruction: The instruction.

    Returns:
        The commands of a shell form (every depth, in the order
        written), or the one command of an exec form.
    """
    if instruction.shell is not None:
        return instruction.shell.commands
    if instruction.json is not None:
        return (
            ShellCommand(
                instruction.json,
                instruction.args_line,
                instruction.args_column,
                "",
                0,
            ),
        )
    return ()


def constructs(instruction: Instruction) -> tuple[str, ...]:
    """Give the names of the shell constructs of an instruction.

    Args:
        instruction: The instruction.

    Returns:
        The names, or none when it has no shell text.
    """
    if instruction.shell is None:
        return ()
    return tuple(item.name for item in instruction.shell.constructs)


def program(command: ShellCommand) -> str:
    """Give the program a command runs.

    That is the first word that is not `NAME=value`, without its
    directory.

    Args:
        command: The command.

    Returns:
        The program, or an empty string if there is none.
    """
    for word in command.words:
        if not is_assignment(word):
            return word.rsplit(SLASH, 1)[-1]
    return ""


def programs(instruction: Instruction) -> tuple[str, ...]:
    """Give the program of each command of an instruction.

    Args:
        instruction: The instruction.

    Returns:
        The programs, in the order written.
    """
    return tuple(program(command) for command in commands(instruction))


def left_of(
    seen: tuple[ShellCommand, ...], index: int
) -> ShellCommand | None:
    """Find the command on the left of a pipe.

    Args:
        seen: The commands.
        index: The place of the command on the right.

    Returns:
        The nearest earlier command at the same depth, or None.
    """
    for earlier in reversed(seen[:index]):
        if earlier.depth == seen[index].depth:
            return earlier
    return None


def pipes(
    instruction: Instruction,
) -> list[tuple[ShellCommand, ShellCommand]]:
    """Find the pipes of an instruction.

    Args:
        instruction: The instruction.

    Returns:
        Each pipe as the command on the left and the command on the
        right, both at the same depth.
    """
    found = []
    seen = commands(instruction)
    for index, command in enumerate(seen):
        left = left_of(seen, index) if command.separator == PIPE else None
        if left is not None:
            found.append((left, command))
    return found


def has_pipe(instruction: Instruction) -> bool:
    """Say whether an instruction has a pipe.

    Args:
        instruction: The instruction.

    Returns:
        Whether it has a pipe.
    """
    return bool(pipes(instruction))


def shell_kind(shell: tuple[str, ...]) -> str:
    """Name the kind of a shell.

    Args:
        shell: The words that start the shell.

    Returns:
        "sh" or "bash" when the shell the RUN uses is one the RUN rules
        judge, else "other".
    """
    name = shell[0].rsplit(SLASH, 1)[-1] if shell else ""
    return name if name in SHELL_PROGRAMS else "other"


def has_pipefail(shell: tuple[str, ...]) -> bool:
    """Say whether the shell is started with `-o pipefail`.

    Args:
        shell: The words that start the shell.

    Returns:
        Whether it is.
    """
    return any(
        shell[index] == "-o" and shell[index + 1] == "pipefail"
        for index in range(len(shell) - 1)
    )


def is_assignment(word: str) -> bool:
    """Say whether a word has the form NAME=value.

    A command may start with such words.

    Args:
        word: The word.

    Returns:
        Whether it is an assignment.
    """
    name, equals, _ = word.partition("=")
    return (
        bool(equals)
        and name.replace("_", "a").isalnum()
        and not name[:1].isdigit()
    )


def call(command: ShellCommand) -> tuple[str, tuple[str, ...]]:
    """Give the program and the arguments of a command.

    `pip3` is `pip`, and `python -m pip` is `pip`, so a rule names the
    tool once.

    Args:
        command: The command.

    Returns:
        The program and the arguments.
    """
    words = list(command.words)
    while words and is_assignment(words[0]):
        words.pop(0)
    if not words:
        return "", ()
    name, arguments = words[0].rsplit(SLASH, 1)[-1], tuple(words[1:])
    if name in PYTHON and arguments[:2] == ("-m", PIP):
        name, arguments = PIP, arguments[2:]
    return (PIP if name == "pip3" else name), arguments


def calls(
    instruction: Instruction, program_name: str
) -> list[tuple[ShellCommand, tuple[str, ...]]]:
    """Find the commands of an instruction that run a program.

    Args:
        instruction: The instruction.
        program_name: The program.

    Returns:
        Each command that runs the program, with its arguments, in the
        order written.
    """
    found = []
    for command in commands(instruction):
        name, arguments = call(command)
        if name == program_name:
            found.append((command, arguments))
    return found


def operands(
    arguments: tuple[str, ...], takes_value: tuple[str, ...] = ()
) -> list[str]:
    """Find the arguments that are not options.

    An option is `-x` or `--name[=value]`. The value of an option in
    `takes_value` is not an operand either.

    Args:
        arguments: The arguments of a command.
        takes_value: The options that take the next word as their
            value.

    Returns:
        The operands.
    """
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
